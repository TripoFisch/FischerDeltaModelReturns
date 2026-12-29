"""No new held years. Re-run the chronological comparisons as diagnostic evidence."""

from __future__ import annotations

import sys
from collections import defaultdict
from dataclasses import dataclass

import numpy as np
from sv_checks import resample
from sv_score import METRICS, group_summary, selection, small, summary

from id_sections import LEGAL, ORACLES, STAGES, pack, prepare, singleton
from id_sources import STARTS, archive, groups, read, save


@dataclass
class Panel:
    key: str
    subject: list
    error: dict
    active: bool
    changes: bool


def compare(q, a, w, v, est):
    speed = np.where(v > 0, v, np.nan)
    values = np.column_stack([a, w, a / w, q / a, speed])
    out = {}
    for label, pred in est.items():
        x, y = pred.T
        velocity = np.log(q) - x
        e = np.column_stack([x, y, x - y, velocity, velocity]) - np.log(values)
        assert np.isfinite(e[:, :4]).all()
        out[label] = np.column_stack([e, values])
    return out


def panel(key, model, year, cut):
    d = archive()[key]
    previous = {r.visit for r in d if r.t < STARTS[cut]}
    available = [r for r in d if STARTS[year] <= r.t < STARTS[year + 1]]
    held = [r for r in singleton(available) if r.v.valid and r.visit not in previous]
    if not held:
        return None
    t, q, y = pack(held)
    a, w = np.exp(y).T
    v = np.array([r.m.velocity if r.m.velocity is not None else np.nan for r in held])
    entries = model.predicted(t, q)
    assert set(LEGAL) <= set(entries)
    # Later locations are unavailable to all entries in the selection.
    oracle = model.given(t, q, held)
    assert set(oracle).isdisjoint(LEGAL)
    changes = any(
        len(g) > 1
        for g in groups([r for r in d if r.t < STARTS[cut]], "measurement").values()
    )
    if not model.storage.allowed:
        for k in ("gate_signed", "gate_tidal"):
            np.testing.assert_array_equal(entries[k], entries["production"])
    return Panel(
        key, held, compare(q, a, w, v, entries | oracle), model.storage.allowed, changes
    )


def tables(panels, eligible=LEGAL):
    scores = defaultdict(lambda: defaultdict(list))
    for p in panels:
        for key in eligible:
            if key in p.error:
                scores[key][p.key].append(p.error[key])
    by = defaultdict(dict)
    aggregate = {}
    for name, stations in scores.items():
        aggregate[name] = group_summary(stations)
        for loc, rows in stations.items():
            x = np.vstack(rows)
            y = {}
            for j, field in enumerate(METRICS):
                z = summary(x[:, j], x[:, j + len(METRICS)])
                y[field] = {k: v for k, v in z.items() if k in ("n", "rmsle", "p50")}
            by[loc][name] = y
    return {"aggregate": aggregate, "by_site": dict(by)}


def by_visit(panels):
    out = {}
    for name in ("production", "gate_signed", "gate_tidal", "visit", "visit_hinge"):
        values = []
        for p in panels:
            idx = defaultdict(list)
            for i, r in enumerate(p.subject):
                idx[r.visit].append(i)
            errors = p.error[name][:, :3]
            station = np.mean(
                [np.mean(errors[g] ** 2, axis=0) for g in idx.values()], axis=0
            )
            values.append(station)
        out[name] = np.sqrt(np.mean(values, axis=0)).tolist()
    return out


def run(stage):
    from id_lock import check, selected

    check()
    if stage == "later":
        selected()
    years = STAGES[stage][1]
    cut = STAGES[stage][0]
    built, info = prepare(cut)
    annual = {}
    for year in years:
        observations = []
        for key, s in built.items():
            p = panel(key, s, year, cut)
            info[key][str(year)] = len(p.subject) if p else 0
            if p:
                observations.append(p)
        annual[year] = observations
    save("support-" + stage, info)
    if stage == "development":
        ranking = selection(tables([p for group in annual.values() for p in group]))
        assert set(ranking["ordered"]) == set(LEGAL)
        save("selection", ranking)
    best = read("selection")["best_challenger"]
    rng = np.random.default_rng(261229)
    for year, groups_for_year in annual.items():
        legal = tables(groups_for_year)
        scores = legal | {
            "bootstrap": resample(legal["by_site"], best, rng),
            "visit": by_visit(groups_for_year),
        }
        save("comparison-" + str(year), scores)
        other = tables(groups_for_year, ("production", *ORACLES))
        impacted = [g for g in groups_for_year if g.changes]
        other.update(
            conflicts=small(tables(impacted, (*LEGAL, "composite"))),
            gated=small(tables([g for g in groups_for_year if g.active])),
            unaffected=small(tables([g for g in groups_for_year if not g.active])),
        )
        save("sensitivity-" + str(year), other)
        print(
            year,
            len(groups_for_year),
            sum(len(g.subject) for g in groups_for_year),
            best,
        )


if __name__ == "__main__":
    run(sys.argv[1])
