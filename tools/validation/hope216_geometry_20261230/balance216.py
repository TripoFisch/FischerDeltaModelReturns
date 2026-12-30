"""Recompute source volumes, with separate mass and footprint counterfactuals."""

from functools import lru_cache

import numpy as np

from transfer216 import issue_inputs, geometry_only, pixels
from margin import survey_lookup, BOX_ALL
from district import grid, landsat
from compare import HERE, IDS, z, inside, report, back
from fields import geometry, inputs, read
from forward import fit
from frame import tile


def forecast(steps, labels, clock, curves):
    b = geometry()[1][0]
    output = []
    for step in steps:
        phase = step["training"]
        older, recent = step["earlier"], step["issue"]
        y = [np.where(tile == phase, labels[t][0], -1) for t in (older, recent)]
        p, h, n = fit(b, *y, phase)
        assert h == step["initial_m"]
        period = (clock[recent] - clock[older]).total_seconds()
        trials = {}
        for name in ("base", "mapped", "wide", "unrestricted"):
            curve = curves[name]
            earlier = sum(curve.volumes(p))
            initial = sum(curve.volumes(h))
            q = (
                max(0.0, (earlier - initial) / period)
                if step["rate"] == "volume"
                else step["q_m3s"]
            )
            if name == "base":
                assert abs(q - max(step["q_m3s"], 0)) < 1.0e-8
            loss = min(initial, q * step["lead_s"])
            remaining = initial - loss
            level = curve.level(remaining)
            residual = abs(initial - loss - sum(curve.volumes(level)))
            assert residual < 1.0e-4
            trials[name] = dict(
                earlier_m3=earlier,
                initial_m3=initial,
                rate_m3s=q,
                removed_m3=loss,
                remaining_m3=remaining,
                h=level,
                error_m3=residual,
            )
        mass = trials["mapped"]["remaining_m3"]
        hmass = curves["base"].level(mass)
        assert abs(curves["base"].volumes(hmass)[0] - mass) < 1.0e-4
        base = trials["base"]["h"]
        # These contrasts are hypotheses about attribution, never model output.
        trials["volume_only"] = dict(h=hmass, remaining_m3=mass)
        trials["uncounted"] = dict(
            h=base,
            remaining_m3=trials["base"]["remaining_m3"],
            unbacked_m3=curves["mapped"].volumes(base)[1],
        )
        output.append(dict(**step, models=trials))
    return output


def operators(u, v):
    @lru_cache(None)
    def raster(dx, dy):
        lon, lat = back.transform(u + dx, v + dy)
        i, j, ok = survey_lookup(lon, lat)
        domain = np.isin(grid(lon, lat), IDS)
        return i, j, ok, domain

    def sample(bed, h):
        def wet(dx, dy):
            i, j, ok, domain = raster(dx, dy)
            return ok & np.where(domain, inside[i, j] & (z[i, j] < h), bed[i, j] < h)

        def f(dx, dy):
            return (
                sum(
                    wet(dx + a, dy + b).astype(int)
                    for a in (-10, 0, 10)
                    for b in (-10, 0, 10)
                )
                / 9
            )

        central = f(0, 0)
        shifted = [f(i, j) for i, j in [(-15, 0), (15, 0), (0, -15), (0, 15)]]
        marginal = 0.5 * central + 0.125 * sum(shifted)
        assert np.all((marginal >= 0) & (marginal <= 1))
        return dict(vote=central, symmetric=marginal), shifted

    return sample


def run():
    district, profiles, curves = geometry_only()
    u, v, use, fold, groups = pixels(district)
    project = operators(u, v)
    info, labels, clock = inputs()
    steps = forecast(issue_inputs(info, labels, clock), labels, clock, curves)
    previous = read(HERE / "future.json")
    assert len(steps) == 12
    old = {
        r["acquisition"][:10]: r
        for r in read(HERE.parent / "new_hope_events_20261230/baseline.json")["earlier"]
    }
    old.update(info["photos"])

    @lru_cache(None)
    def sensor(key):
        ok, obs = landsat(key, old[key], BOX_ALL)
        return ok[use], obs[use]

    dry = np.ones_like(fold, bool)
    for day in ("1985-09-26", "1985-11-06"):
        seen, water = sensor(day)
        dry &= seen & ~water
    scores = {}
    groups["far"] = groups["far"] & groups["fringe"]
    for s in steps:
        ok, truth = sensor(s["target"])
        use_now = ok & dry & (fold != s["training"])
        summary = scores.setdefault(s["rate"], {}).setdefault(s["target"], {})
        for k, r in s["models"].items():
            name = {"uncounted": "mapped", "volume_only": "base"}.get(k, k)
            responses, shifted = project(profiles[name], r["h"])
            result = summary.setdefault(
                k, dict(shifts=[0, 0, 0, 0], vote={}, symmetric={})
            )
            for i, a in enumerate(shifted):
                result["shifts"][i] += int(np.sum(((a > 0.5) != truth) & use_now))
            for support, fr in responses.items():
                wet = fr > 0.5
                assert r["remaining_m3"] or not wet.any()
                for label, area in groups.items():
                    here = area & use_now
                    d = result[support].setdefault(
                        label, dict(n=0, wrong=0, false=0, missed=0, square=0.0)
                    )
                    d["n"] += int(here.sum())
                    d["wrong"] += int(np.sum(here & (wet != truth)))
                    d["false"] += int(np.sum(here & wet & ~truth))
                    d["missed"] += int(np.sum(here & ~wet & truth))
                    d["square"] += float(np.sum((fr[here] - truth[here]) ** 2))
                    assert d["wrong"] == d["false"] + d["missed"]
    for mode, by_day in scores.items():
        for day, row in by_day.items():
            ref = previous["scores"][mode][day]
            for label in groups:
                for oldname, newname in [
                    ("base_budget_vote", "base"),
                    ("mapped_stage_vote", "mapped"),
                ]:
                    known = ref[oldname][label]
                    candidate = row[newname]["vote"][label]
                    assert known["n"] == candidate["n"]
                    if mode == "jones" or newname == "base":
                        assert candidate["wrong"] == known["error"]
    return dict(steps=steps, scores=scores)


if __name__ == "__main__":
    assert __debug__
    result = run()
    report(result, HERE / "balanced.json")
    for mode, views in result["scores"].items():
        for day, row in views.items():
            for op in ["vote", "symmetric"]:
                print(
                    mode,
                    day,
                    op,
                    [
                        (k, v[op]["total"]["wrong"], round(v[op]["total"]["square"], 1))
                        for k, v in row.items()
                    ],
                )
