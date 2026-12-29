"""Specified A3W scaling challenge. No coefficients fitted on target measurements."""

import json
from itertools import product
from pathlib import Path

import numpy as np

from audit_angles import decode
from laboratory import AREA, OPENING, STORE, G, lock, save, sha


def head_for_flux(name, e, x, d):
    """Invert for upstream-minus-downstream head in feet at prescribed velocity head e."""
    if name == "opening":
        assert max(e) < d
        return x + e / (1 - e / d)
    assert name in ("series", "product")
    low = np.zeros_like(e)
    high = np.full_like(e, 10.0)

    def implied(h):
        loss = (x / h) ** 2 + h / d
        if name == "product":
            loss += x * x / (h * d)
        return h / (1.0 + loss)

    assert (implied(high) > e).all()
    for _ in range(64):
        mid = 0.5 * (low + high)
        mask = implied(mid) < e
        low = np.where(mask, mid, low)
        high = np.where(mask, high, mid)
    assert np.max(abs(implied(high) - e)) < 1.0e-12
    return high


def reference():
    lock("vectors.sha256")
    lock("angles.sha256")
    curves = json.loads(Path("learned.json").read_text())
    audit = json.loads(Path("vectors.json").read_text())
    assert audit["private"] == sha(STORE / "laboratory.npz")
    assert curves["g_ft_s2"] == G and curves["source_diameter_ft"] == 4.0
    return curves["curves"], decode()


def measures(v):
    return {
        "bias": np.mean(v),
        "mae": np.mean(abs(v)),
        "rmse": np.sqrt(np.mean(v**2)),
        "worst": max(abs(v)),
    }


def grade(grid, obs, kinetic):
    # Grid dimensions [signed q marker shift, signed head uncertainty, observation]
    assert grid.shape == (3, 3, len(obs))
    residual = grid[1, 1]
    predicted = residual + obs
    loo = np.sqrt((np.sum(residual**2) - residual**2) / (len(obs) - 1))
    bounds = np.sqrt(np.mean(grid**2, axis=2))
    return {
        **measures(residual),
        "single_deletion_rmse_range": [min(loo), max(loo)],
        "same_sign_shift_rmse_range": [bounds.min(), bounds.max()],
        "predicted_loss_ratio_range": [
            min(predicted / kinetic),
            max(predicted / kinetic),
        ],
        "excess_above_one_velocity_head_mean": np.mean(predicted - kinetic),
        "nonnegative_rms_excess_demand": np.sqrt(
            np.mean(np.maximum(predicted - kinetic, 0) ** 2)
        ),
    }


def learned(curves, e, weight, threshold):
    ratio = 10 / 4
    for name, curve in curves.items():
        if "coefficient" in curve:
            yield name, e / curve["coefficient"] ** 2
            continue
        x, d = curve["scales_ft"]
        yield name + "_height", head_for_flux(name, e, x * ratio, d * ratio)
        yield name + "_absolute", head_for_flux(name, e, x, d)
        yield name + "_equivalent_weight", head_for_flux(name, e, weight, d * ratio)
        yield (
            name + "_opening_measurement",
            head_for_flux(name, e, threshold, d * ratio),
        )


def evaluate(panel, fun):
    q, h, v = [
        np.concatenate([t[k] for t in panel])
        for k in ("flow", "system_head", "kinetic")
    ]
    dr, dh = [
        np.repeat([t["checks"][k] for t in panel], 4)
        for k in ("flow_marker_half_width_cfs", "head_marker_half_width_ft")
    ]
    dh += 0.004
    residuals = {}
    for iq, ih in product((-1, 0, 1), repeat=2):
        e = ((q + iq * dr) / AREA) ** 2 / (2 * G)
        reports = dict(fun(e, panel))
        for tag, pred in reports.items():
            value = residuals.setdefault(tag, np.empty((3, 3, len(h))))
            value[1 + iq, 1 + ih] = pred - h - ih * dh
    return {
        "n": len(h),
        "whole_loss_ratio_range": [min(h / v), max(h / v)],
        "mean_head_above_one_velocity_ft": np.mean(h - v),
        "reported_loss_ft_range": [min(h), max(h)],
        "cases": {k: grade(grid, h, v) for k, grid in residuals.items()},
    }


def main():
    identity = lock("transfer.sha256")
    curves, traces = reference()
    report = {}
    for i in OPENING:
        # Recovered with the report's own Q on maximum-submergence trials.
        # Never count the reconstructed-weight sensitivity as independent evidence.
        weight = traces[i, 1]["checks"]["equal_arm_weight_head_median_ft"]
        assert weight > 0

        def laws(e, panel, w=weight, t=OPENING[i]):
            for method, h in learned(curves, e, w, t):
                assert np.isfinite(h).all() and min(h - e) >= -1.0e-12
                yield method, h

        p = report[i] = {"opening_ft": OPENING[i], "equivalent_loading_ft": weight}
        for name, heads in (("low", [0]), ("high", [1]), ("all", [0, 1])):
            row = evaluate([traces[i, d] for d in heads], laws)
            p[name] = row
        print(
            "inserts",
            i,
            [
                (k, round(z["rmse"], 4))
                for k, z in p["all"]["cases"].items()
                if k.startswith("series") or k in ("fixed", "calibrated")
            ],
        )
    save(
        "transfer.json",
        {
            "identity": identity,
            "units": "System head at measured discharge in prototype feet. Diagnostic only.",
            "by_inserts": report,
        },
    )


if __name__ == "__main__":
    main()
