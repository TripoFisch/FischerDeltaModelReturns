"""Estimate a single current volume on the image geometry, leaving the sink fixed."""

import math
import numpy as np
from outlet_sources import emit, FLOOD, clocks
from shared_volume import observe, volume_map, wet_range
from area_start import invert
from rebank_inputs import FIXED
from cell_owner import geometry
from water_balance import storage, records, volume


def location(critical, truth):
    """Exact constant-stage training loss. Retain tied elevation groups."""
    if len(critical) != len(truth) or not len(critical):
        raise ValueError("Missing location data")
    levels, group = np.unique(critical[np.isfinite(critical)], return_inverse=True)
    headings = truth[np.isfinite(critical)]
    # When a cell wets, each true positive displaces one error, each false
    # positive creates one. Permanently unreachable wet cells remain errors.
    contributions = np.bincount(group, weights=np.where(headings, -1.0, 1.0))
    loss = int(truth.sum()) + np.r_[0.0, np.cumsum(contributions)]
    best = loss.min()
    active = loss == best
    spans = np.diff(np.r_[0, active.astype(int), 0])
    intervals = []
    for first, stop in zip(np.flatnonzero(spans == 1), np.flatnonzero(spans == -1)):
        lo = float(levels[first - 1]) if first > 0 else 0.0
        hi = float(levels[stop - 1]) if stop <= len(levels) else math.inf
        if math.isfinite(hi):
            intervals.append((lo, hi))
    if not intervals:
        return dict(saturated=True)
    span = max(intervals, key=lambda x: x[1] - x[0])
    v = sum(span) * 0.5
    assert int(((v > critical) != truth).sum()) == best
    return dict(
        saturated=bool(active[-1]),
        lower_m3=span[0],
        upper_m3=span[1],
        middle_m3=v,
        finite_optima=len(intervals),
        wrong=int(best),
    )


def local_tests():
    rng = np.random.default_rng(436)
    for _ in range(256):
        z = rng.choice([1.0, 1.0, 2.0, 4.0, 6.0, np.inf], size=20)
        wet = rng.uniform(size=len(z)) > 0.4
        fit = location(z, wet)
        expected = min(int(((v > z) != wet).sum()) for v in [0.0, 1.5, 3.0, 5.0, 7.0])
        if "middle_m3" in fit:
            assert fit["wrong"] == expected
            assert fit == location(z[::-1], wet[::-1])
        else:
            assert int(((7.0 > z) != wet).sum()) == expected
    assert location(np.array([1.0, 2.0]), np.ones(2, bool)) == {"saturated": True}
    mixed = location(np.array([1.0, 1.0, 2.0, np.inf]), np.array([1, 0, 0, 1], bool))
    assert mixed["middle_m3"] == 1.0 and mixed["wrong"] == 2


def initialization(view, table, fold, phase):
    for screen, (ok, labels) in view.items():
        rules = (
            ["qa"]
            if screen == "direct"
            else ["qa", "ledaps", "any", "reachable", "agreement", "spatial"]
        )
        keep = ok & (fold == phase)
        for rule in rules:
            nominal = keep.copy()
            if rule == "reachable":
                nominal &= np.isfinite(table)
            if rule in ("agreement", "spatial"):
                nominal &= labels["qa"] == labels["ledaps"]
            if rule == "spatial":
                fit = location(table[nominal], labels["qa"][nominal])
            else:
                key = {"agreement": "qa", "reachable": "any"}.get(rule, rule)
                fit = invert(np.sort(table[nominal]), wet_range(labels, key, nominal))
            fit.update(
                original_cells=int(keep.sum()),
                available=int(nominal.sum()),
                unreachable=int((keep & ~np.isfinite(table)).sum()),
            )
            yield screen + "_" + rule, fit


def run():
    local_tests()
    curve = storage()
    g = geometry()
    threshold = volume_map(g, 0.5)
    source = records()
    rows = []
    for a, b in zip(FLOOD[1:], FLOOD[2:]):
        view = observe(g, a)
        total = FIXED * (clocks()[b] - clocks()[a]).total_seconds()
        for phase in (0, 1):
            issue = next(s for s in source if s["phase"] == phase and s["b"] == a)
            previous = dict(
                lower_m3=issue["end_m3"],
                upper_m3=issue["end_m3"],
                middle_m3=issue["end_m3"],
            )
            for mode, estimate in [
                ("original", previous),
                *initialization(view, threshold, g["fold"], phase),
            ]:
                row = dict(
                    training=phase, origin=a, target=b, mode=mode, estimate=estimate
                )
                if "middle_m3" in estimate:
                    predictions = []
                    for key in ["lower_m3", "middle_m3", "upper_m3"]:
                        begin = estimate[key]
                        out = min(total, begin)
                        end = begin - out
                        z = curve.level(end)
                        assert abs(volume(curve, z) + out - begin) < 1.0e-4
                        predictions.append(end)
                    assert predictions == sorted(predictions)
                    row.update(
                        start_m=curve.level(estimate["middle_m3"]),
                        proposal_m3=predictions,
                    )
                rows.append(row)
    assert len(rows) == 84
    emit(
        dict(
            states=rows,
            reference_m3s=FIXED,
            synthetic_trials=256,
            support="One issue view and two established dry masks. Training and verification do not overlap. A spatial optimum is a loss minimum, not a statistical interval.",
        ),
        "single_states",
    )
    print(
        len(rows),
        "states, no finite estimate",
        sum("proposal_m3" not in r for r in rows),
        "optimum at infinity",
        sum(r["estimate"].get("saturated", False) for r in rows),
    )


if __name__ == "__main__":
    run()
