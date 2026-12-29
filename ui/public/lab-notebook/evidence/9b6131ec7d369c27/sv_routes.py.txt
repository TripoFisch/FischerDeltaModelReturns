"""Trace channel metadata through the runner's actual gauge selection and borrowing."""

import sys
from functools import lru_cache

import numpy as np
from fdmr_plugins.river_routing import fields
from fdmr_runner.publish import river_chain

from sv_checks import compact_rows
from sv_fold import STAGES, panels, ready
from sv_measure import STARTS, observations
from sv_score import differences, small, tables
from sv_sources import REGION, read, save


@lru_cache
def routes():
    data = {}
    for key, method in read("registry")["methods"].items():
        gs, c = river_chain(REGION.parent, key)
        data[key] = (gs, c, method)
    return data


def active():
    groups = {}
    for key, (gs, c, method) in routes().items():
        for g in gs:
            if method == fields.POWER_LAW and g.place_site:
                groups.setdefault(g.place_site, []).append(key)
    return groups


def archive(cut):
    return {
        k: [v.m for v in observations(k, cut)[1]] for k in read("sources")["available"]
    }


def fit(gs, c, method, data, cut, omit=None):
    def inputs(site):
        return [] if site == omit else data.get(site, [])

    try:
        result = fields.fit_shapes(gs, c, inputs, method, now=STARTS[cut])
    except (ZeroDivisionError, ValueError) as e:
        return {}, {}, type(e).__name__
    direct = {
        g.site: g
        for g in gs
        if g.place_site
        and inputs(g.place_site)
        and sum(bool(m.area and m.width and m.flow > 0) for m in inputs(g.place_site))
        >= 8
        and len(
            {m.flow for m in inputs(g.place_site) if m.flow > 0 and m.area and m.width}
        )
        >= 2
    }
    # Confirm each direct source with an isolated, no-donor call. Neighbor
    # shapes are the same object in the production result. Equal coefficients
    # by themselves cannot establish which gauge was used.
    verified = {}
    for name, g in direct.items():
        try:
            alone = fields.fit_shapes([g], c, inputs, method, now=STARTS[cut])
        except (ValueError, ZeroDivisionError):
            continue
        assert alone[name] == result[name]
        verified[name] = g
    source = {}
    for g in gs:
        if method == fields.WIDE_CHANNEL:
            source[g.site] = "registered uniform"
        else:
            matches = [n for n in verified if result[n] is result[g.site]]
            source[g.site] = matches[0] if len(matches) == 1 else "unknown"
    return result, source, None


def report(data, cut):
    record = {}
    for key, (gs, c, method) in routes().items():
        _shapes, source, reason = fit(gs, c, method, data, cut)
        notes = {}
        for g in gs:
            donor = source.get(g.site)
            distance = abs(c[donor] - c[g.site]) if donor in c else None
            notes[g.site] = {
                "role": g.role,
                "shape_site": g.place_site,
                "method": method,
                "direct": donor == g.site,
                "donor": donor,
                "distance_m": distance,
                "chainage_m": c[g.site],
                "unsupported": reason,
            }
        record[key] = notes
    return record


def donor_results(groups, data, cut):
    out = {}
    pieces = {}
    by_site = {}
    for g in groups:
        keys = active().get(g.key, [])
        if len(keys) != 1:
            continue
        key = keys[0]
        gs, c, method = routes()[key]
        station = next(v.site for v in gs if v.place_site == g.key)
        shapes, source, why = fit(gs, c, method, data, cut, g.key)
        note = {"reach": key, "station": station, "unsupported": why}
        out[g.key] = note
        if not shapes or source[station] == "unknown":
            continue
        direct = [v.site for v in gs if source[v.site] == v.site]
        donor = source[station]
        assert donor != station and donor in direct
        x = c[station]
        distance = np.array([abs(x - c[i]) for i in direct])
        q = g.targets.q

        def prediction(n, shapes=shapes, q=q):
            r = shapes[n]
            return np.log(np.column_stack([r.area(q), r.width(q)]))

        points = np.array([prediction(i) for i in direct])
        near = prediction(donor)
        by = {
            "production": g.forecast()["production"],
            "nearest": near,
            "inverse": np.average(
                points, weights=1.0 / np.maximum(1.0, distance), axis=0
            ),
        }
        lower = [i for i in direct if c[i] < x]
        upper = [i for i in direct if c[i] > x]
        if lower and upper:
            lo = max(lower, key=c.get)
            hi = min(upper, key=c.get)
            f = (x - c[lo]) / (c[hi] - c[lo])
            by["bracket"] = (1.0 - f) * prediction(lo) + f * prediction(hi)
            by["near_bracket"] = near
        address = next(u.place_site for u in gs if u.site == donor)
        support = [m.flow for m in data[address] if m.flow > 0 and m.width and m.area]
        outside = (q < min(support)) | (q > max(support))
        note.update(
            donor=donor,
            donor_site=address,
            distance_m=min(distance),
            n=len(q),
            measured_range=[min(support), max(support)],
            outside=int(outside.sum()),
            bracket="bracket" in by,
        )
        err, _ = differences(g, by)
        by_site[g.key] = {k: compact_rows([v]) for k, v in err.items()}
        for name, z in err.items():
            for tag, take in [
                ("all", np.ones(len(q), bool)),
                ("outside", outside),
                ("inside", ~outside),
            ]:
                pieces.setdefault(tag + "_" + name, []).append(z[take])
    return {
        "support": out,
        "by_site": by_site,
        "results": {name: compact_rows(z) for name, z in pieces.items()},
    }


def stage_test(stage):
    ready(stage)
    cut = STAGES[stage][0]
    data = archive(cut)
    sources = report(data, cut)
    output = {"active": active(), "routes": sources, "years": {}}
    winner = read("challenger")["best_challenger"]
    from dataclasses import replace

    from sv_moon import Alternative

    primary = read("choice")["best_challenger"]
    models = {}
    for year, groups in panels(stage)[0].items():
        named = {}
        for label, on in (("registered", True), ("other", False)):
            sample = []
            for g in groups:
                if (g.key in active()) != on:
                    continue
                if g.key not in models:
                    models[g.key] = Alternative(g.key, g.model, cut)
                sample.append(replace(g, model=models[g.key]))
            named[label] = small(tables(sample, names=["production", primary, winner]))
        output["years"][year] = named
        save("neighbors-" + year, donor_results(groups, data, cut))
    save("routing-" + stage, output)
    print(stage, len(active()), len(models))


if __name__ == "__main__":
    stage_test(sys.argv[1])
