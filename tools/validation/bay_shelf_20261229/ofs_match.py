"""Matched forecast-only records from NCEI. Remove the local datum difference."""

from __future__ import annotations

import json
from pathlib import Path

import numpy as np
from support_strait import dump

from archive_shelf import DAYS, LEVELS, ST
from shelf_scores import targets

MODELS = ("control", "weighted", "published", "published_weighted", "annual15")
MINIMUM = 40


def align(y, models, shared=False):
    ok = np.isfinite(y)
    for arr in models.values():
        assert arr.shape == y.shape
        ok &= np.isfinite(arr)
    if shared:
        ok &= ok.all(2)[:, :, None]
    ok &= (ok.sum(1) >= MINIMUM)[:, None, :]
    n = ok.sum(1)
    centered = {}
    for k, model in models.items():
        delta = np.where(ok, model - y, 0.0)
        mean = delta.sum(1) / np.maximum(n, 1)
        centered[k] = np.where(ok, delta - mean[:, None, :], np.nan)
        np.testing.assert_allclose(np.nansum(centered[k], axis=1), 0.0, atol=1e-10)
    return n, centered


def panel(y, models, subset, shared=False):
    selected = np.array(subset)
    n, errors = align(
        y[:, :, selected], {k: m[:, :, selected] for k, m in models.items()}, shared
    )
    launches = (n > 0).sum(0)
    eligible = launches >= 4
    valid = np.array(LEVELS)[selected][eligible].tolist()
    result = {
        "requested": np.array(LEVELS)[selected].tolist(),
        "eligible": valid,
        "days": DAYS,
        "hours": n.tolist(),
        "starts": launches.tolist(),
        "pairs": n.sum(0).tolist(),
    }
    if not eligible.any():
        return result
    estimates = {}
    for key, error in errors.items():
        e = error[:, :, eligible]
        count = n[:, eligible]
        totals = count.sum(0)
        sse = np.nansum(e * e, axis=1)
        single = np.sqrt(sse.sum(0) / totals)
        launches = np.sqrt(sse / np.maximum(count, 1))
        both = (count > 0).all(1)
        deleted = np.sqrt(np.maximum(0, sse.sum(0) - sse) / (totals - count)).mean(1)
        estimates[key] = {
            "rmse_m": single.tolist(),
            "equal_rmse_m": single.mean(),
            "delete_one_m": deleted.tolist(),
            "mae_m": np.nanmean(abs(e), axis=(0, 1)).tolist(),
            "complete_cycle_rmse_m": launches[both].mean(1).tolist(),
            "complete_days": np.array(DAYS)[both].tolist(),
        }
    result["models"] = estimates
    comparison = {}
    for k in MODELS:
        a = estimates[k]
        b = estimates["sfbofs"]

        def compare(field, a=a, b=b):
            diff = np.array(a[field]) - np.array(b[field])
            return {
                "wins": int((diff < -1e-12).sum()),
                "losses": int((diff > 1e-12).sum()),
                "ties": int((abs(diff) <= 1e-12).sum()),
                "change_m": diff.tolist(),
            }

        comparison[k] = {
            "average_change_m": a["equal_rmse_m"] - b["equal_rmse_m"],
            "stations": compare("rmse_m"),
            "cycles": compare("complete_cycle_rmse_m"),
            "drop_day": compare("delete_one_m"),
        }
    result["vs_sfbofs"] = comparison
    return result


def main():
    data = dict(np.load(ST / "inputs.npz"))
    ncei = json.loads(Path("ncei.json").read_bytes())
    decisions = {}
    wet = np.ones(len(LEVELS), dtype=bool)
    zeta = np.load(ST / "ofs.npz")["zeta"][:, 1:, :]
    assert zeta.shape == (len(DAYS), 48, len(LEVELS))
    for d, row in ncei["cycles"].items():
        if "geometry" not in row:
            assert not np.isfinite(zeta[DAYS.index(d)]).any()
            continue
        for j, s in enumerate(LEVELS):
            station = row["geometry"][s]
            if not station["candidate"]:
                assert not np.isfinite(zeta[DAYS.index(d), :, j]).any()
            wet[j] &= station["fully_wet"]
    subsets = {"all": np.arange(len(LEVELS)), "wet": np.flatnonzero(wet)}
    for gap, field, label in (
        (1, "obs", "primary"),
        (5, "obs", "early"),
        (2, "obs", "two"),
        (1, "raw", "finite"),
    ):
        with np.load(ST / f"forecast-{gap}.npz") as f:
            inputs = {k: f[k][:, :48, :7] for k in MODELS}
        inputs["sfbofs"] = zeta
        y = targets(data, field)[:, :48, :7]
        decisions[label] = {}
        for key, ix in subsets.items():
            decisions[label][key] = panel(y, inputs, ix)
            decisions[label][key + "_shared"] = panel(y, inputs, ix, shared=True)
        if label == "primary":
            n, e = align(y, inputs)
            np.savez_compressed("errors-sfbofs.npz", issue=data["origin"], pairs=n, **e)
    dump("sfbofs", decisions)
    for k, q in decisions["primary"].items():
        print(
            k,
            q["starts"],
            {
                m: round(100 * v["equal_rmse_m"], 3)
                for m, v in q.get("models", {}).items()
            },
        )


def test_center():
    t = np.arange(48.0)
    y = np.sin(t[None, :, None] / 3) + np.ones((6, 1, 2))
    p = y + np.arange(6.0)[:, None, None]
    p[0, :8, 0] = np.nan
    p[2, :9, 1] = np.nan
    n, r = align(y, {"constant": p})
    assert n[0, 0] == 40 and n[0, 1] == 48 and n[2, 1] == 0
    np.testing.assert_allclose(np.nan_to_num(r["constant"]), 0.0, atol=1e-10)
    n, _ = align(y, {"constant": p}, True)
    assert n[0, 0] == n[0, 1] == 40 and n[2, 0] == n[2, 1] == 0


if __name__ == "__main__":
    main()
