"""Exact reading-level margins for fixed forecasts, grouping repeated target times."""

from __future__ import annotations

import sys

import numpy as np

from collect_strait import LEVELS, METERS
from forecast_strait import HOUR, LEADS, STORE, calendar
from score_strait import paired
from support_strait import civil, dump


def margin(t, y, x, b, coverage, scatter=None):
    """One vector error budget per distinct time. Norm is Euclidean."""
    mask = np.isfinite(y).all(2) & np.isfinite(x).all(2) & np.isfinite(b).all(2)
    mask &= (mask.sum(1) >= coverage * mask.shape[1])[:, None]
    if not mask.any():
        return {"pairs": 0}
    clock, index = np.unique(t[mask], return_inverse=True)
    gap = x[mask] - b[mask]
    e1 = ((x[mask] - y[mask]) ** 2).sum(1)
    e0 = ((b[mask] - y[mask]) ** 2).sum(1)
    a = np.bincount(index, weights=e1 - e0)
    slope = np.column_stack([np.bincount(index, weights=c) for c in gap.T])
    size = np.linalg.norm(slope, axis=1)
    signed = a.sum()
    if abs(signed) < 1e-15:
        return {"pairs": len(index), "tie": True}
    variable = 2 * size.sum()
    constant = 2 * np.linalg.norm(slope.sum(0))
    leverage = int(np.argmax(a * np.sign(signed)))
    out = {
        "pairs": len(index),
        "times": len(clock),
        "rmse": np.sqrt(e1.mean()),
        "reference_rmse": np.sqrt(e0.mean()),
        "winner": "candidate" if signed < 0 else "reference",
        "radius_cm": 100 * abs(signed) / variable,
        "constant_cm": 100 * abs(signed) / constant if constant > 1e-12 else None,
        "survives_1cm": bool(abs(signed) > 0.01 * variable),
        "largest_target": civil(clock[leverage]),
        "survives_deletion": bool((signed - a[leverage]) * signed > 0),
    }
    if scatter is not None:
        sig = scatter[mask]
        limits = np.zeros(len(clock))
        np.maximum.at(limits, index, sig)
        ok = np.isfinite(limits) & (limits >= 0)
        out["missing_scatter"] = int((~ok).sum())
        out["survives_scatter"] = (
            bool(abs(signed) > 2 * size @ limits) if ok.all() else None
        )
    return out


def run(sample):
    src = np.load(sample + "-inputs.npz")
    issued = np.load(STORE / f"water-{sample}-1.npz")["t"]
    valid = issued[np.isin(issued, calendar(sample))]
    t = valid[:, None] + HOUR * LEADS
    y, models = paired(sample, sources=["orbit"])
    sig = src["scatter"][np.searchsorted(src["t"], t)]
    out = {}
    for name, n in (("whole", 336), ("short", 48)):
        group = {}
        for j, s in enumerate(LEVELS):
            group[s] = {}
            for candidate in ("long", "long_both"):
                for ref in ("control", "published", "reference_adjusted"):
                    arrays = [
                        d[:, :n, j : j + 1] for d in (y, models[candidate], models[ref])
                    ]
                    group[s][candidate + "_vs_" + ref] = margin(
                        t[:, :n], *arrays, 0.9, sig[:, :n, j]
                    )
        for s in [*METERS, *[k + "_b2" for k in METERS[1:]]]:
            p = STORE / f"{s}-{sample}-1.npz"
            if not p.exists():
                group[s] = {}
                continue
            data = np.load(p)
            index = data["indices"][:, :n]
            arr = src[s]
            clocks = arr[index, 0]
            strict = bool(np.all(arr[index[index >= 0], 5] == 1))
            group[s] = {"vertically_verified": strict}
            for candidate in ("mixed", "quadratic"):
                matrix = (
                    data
                    if candidate == "mixed"
                    else np.load(STORE / f"extra-{s}-{sample}-1.npz")
                )
                for ref in ("control", "published"):
                    group[s][candidate + "_vs_" + ref] = margin(
                        clocks,
                        data["observed"][:, :n],
                        matrix[candidate][:, :n],
                        data[ref][:, :n],
                        0.7,
                    )
        out[name] = group
    dump(sample + "-margins", out)
    for k, v in out["whole"].items():
        if not v:
            print(k, "absent")
            continue
        print(
            k,
            [
                round(r["radius_cm"], 2)
                for r in v.values()
                if isinstance(r, dict) and "radius_cm" in r
            ],
        )


def test_repeated_target_cancellation():
    t = np.array([[0, 1], [1, 2]])
    alternative = np.array([[[0.0], [1.0]], [[-1.0], [1.0]]])
    baseline = np.zeros_like(alternative)
    # Two uses of hour 1 have opposite first derivatives. Only the last
    # measurement can change the sign, requiring a 1.5 m perturbation.
    result = margin(t, baseline, alternative, baseline, 1)
    assert result["radius_cm"] == 150
    assert result["constant_cm"] == 150


def test_vector_threshold():
    t = np.array([[0, 1]])
    alternative = np.array([[[0.03, 0.04]], [[0.03, 0.04]]]).reshape(1, 2, 2)
    zero = np.zeros_like(alternative)
    result = margin(t, zero, alternative, zero, 1)
    assert abs(result["radius_cm"] - 2.5) < 1e-9
    assert result["survives_1cm"]


if __name__ == "__main__":
    for name in sys.argv[1:]:
        run(name)
