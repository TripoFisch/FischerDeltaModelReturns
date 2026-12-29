"""Separate reported inflow, export and depletion changes at their own sign."""

import json
from pathlib import Path
from unittest.mock import patch

import numpy as np

import account as a

NAMES = ("SAC", "SJR", "YOLO", "remaining_inflow", "minus_exports", "minus_CD")
STAGES = ("Freeport", "plus_SJR", "plus_Yolo", "all_inflows", "minus_exports", "full")
BANDS = ("all", "low", "high")


def series():
    with patch.object(a, "FIELDS", (*a.FIELDS, "YOLO", "SJR")):
        rates, meta = a.dayflow()
    assert meta["outside_two_cfs"] == 0
    assert (
        meta["years"]
        == json.loads(Path("outflow-audit.json").read_bytes())["dayflow"]["years"]
    )
    dates = sorted(rates)

    def column(key):
        return np.array([rates[d][key] for d in dates]) * a.CFS

    sac, sjr, yolo = map(column, ("SAC", "SJR", "YOLO"))
    rest = column("TOT") - sac - sjr - yolo
    terms = np.column_stack((sac, sjr, yolo, rest, -column("EXPORTS"), -column("CD")))
    out = column("OUT")
    gap = terms.sum(axis=1) - out
    assert np.max(np.abs(gap)) < 2 * a.CFS
    assert np.isfinite(terms).all()
    return dates, terms, out


def inspect(dates, terms, out, clock, observations, delay, previous):
    days = sorted(observations)
    index = {d: i for i, d in enumerate(dates)}
    now = np.array([index[d] for d in days], int)
    old = now - delay
    assert np.all(old >= 0)
    assert all(dates[i] + delay * a.DAY == d for i, d in zip(old, days, strict=True))
    target = out[now]
    low, high = previous[clock]["out_quartiles_m3s"]
    assert np.allclose(
        [low, high], np.quantile(target, [0.25, 0.75]), atol=1.0e-10, rtol=0.0
    )
    source = np.array([observations[d]["q"] for d in days]) * a.CFS
    components = terms[old].copy()
    components[:, 0] = source
    preds = np.cumsum(components, axis=1)
    signed = preds - target[:, None]
    gap = terms[now].sum(axis=1) - target
    assert (
        np.max(np.abs(signed[:, -1] - (components - terms[now]).sum(axis=1) - gap))
        < 1.0e-9
    )
    summary = {}
    masks = np.stack((np.ones(len(days), bool), target <= low, target >= high))
    acceptable = np.ones(len(STAGES), bool)
    for group, mask in zip(BANDS, masks, strict=True):
        errors = {}
        for i, name in enumerate(STAGES):
            m = a.compare(preds[mask, i], target[mask])
            m["over_days"] = int((signed[mask, i] > 0).sum())
            m["under_days"] = int((signed[mask, i] < 0).sum())
            acceptable[i] &= m["mean_absolute_fraction"] < 0.10 and m["wrong_sign"] == 0
            errors[name] = m
        terms_by_name = {
            k: float(x)
            for k, x in zip(NAMES, components[mask].mean(axis=0), strict=True)
        }
        terms_by_name["Freeport"] = terms_by_name.pop("SAC")
        summary[group] = {
            "target_n": int(mask.sum()),
            "terms_m3s": terms_by_name,
            "metrics": errors,
        }
    est = previous[clock]["days"]["1"]["all"]["freeport_minus_out"]
    assert (
        max(abs(summary["all"]["metrics"]["Freeport"][k] - v) for k, v in est.items())
        < 1.0e-8
    )
    return summary, acceptable, signed, masks


def main():
    for line in Path("supply.sha256").read_text().splitlines():
        h, f = line.split("  ", 1)
        assert h == a.sha(Path(f))
    dates, terms, out = series()
    measured, meta = a.discharge()
    assert meta == json.loads(Path("outflow-audit.json").read_bytes())["freeport"]
    prev = json.loads(Path("outflow-comparison.json").read_bytes())
    archive = {}
    result = {"columns": STAGES, "bands": BANDS, "clocks": {}, "primary": "fixed_pst"}
    passes = np.ones(len(STAGES), bool)
    for clock, obs in measured.items():
        pair = {}
        for lag in [0, 1]:
            reports, ok, signed, masks = inspect(
                dates, terms, out, clock, obs, lag, prev
            )
            passes &= ok
            pair[lag] = reports
            archive[f"{clock}_{lag}"] = signed
            archive[clock + "_masks"] = masks
            print(
                clock,
                lag,
                np.round(
                    [
                        r["mean_absolute_fraction"]
                        for r in reports["all"]["metrics"].values()
                    ],
                    3,
                ),
            )
        result["clocks"][clock] = pair
    path = Path("budget-errors.npz")
    np.savez_compressed(path, **archive)
    result["sha256"] = a.sha(path)
    result["passes"] = {k: bool(v) for k, v in zip(STAGES, passes, strict=True)}
    print("All checks", result["passes"])
    a.store("budget-daily", result)


if __name__ == "__main__":
    main()
