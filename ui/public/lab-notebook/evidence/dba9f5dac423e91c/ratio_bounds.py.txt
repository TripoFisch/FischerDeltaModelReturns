"""Sensitivity of a paired model comparison to a common uncertain optical scale."""

import json
import sys
from collections import Counter
from datetime import UTC, datetime, timedelta
from pathlib import Path
from unittest.mock import patch

import analyze
import anchor
import numpy as np
import replay
from grain_audit import samples
from river_events import SPECS, observations


def scales(site, issue):
    cutoff = (
        (datetime.fromtimestamp(issue, UTC) - timedelta(days=90, hours=8))
        .date()
        .isoformat()
    )
    values = []
    methods = Counter()
    spec = SPECS[site]
    a, b = spec["relation"]["a"], spec["relation"]["b"]
    for r in samples():
        if r["site"] != anchor.CODES[site] or not r["cdec"] or r["level"] != "upper":
            continue
        if r["unit"] != spec["parameter"].split("_")[-1].upper():
            raise ValueError("Instrument changed")
        if not r["analyzed"] or r["analyzed"] >= cutoff:
            continue
        day = (
            (datetime.fromisoformat(r["time"]) - timedelta(hours=8)).date().isoformat()
        )
        if day > r["analyzed"]:
            raise ValueError("Clock mismatch")
        methods[r["method"]] += 1
        values.append(float(r["ssc"]) / (10**b * float(r["cdec"]) ** a))
    out = {"bottles": len(values), "methods": methods}
    if len(values) >= 10:
        out["central"] = np.percentile(values, [10, 90]).tolist()
        out["extent"] = [min(values), max(values)]
    return out


def nominal(z, y, h):
    if not np.isfinite(z + y + h).all() or min(np.min(y), h) < 0 or np.min(z) < 0:
        raise ValueError("Invalid optical or channel estimate")

    def pair(errors):
        return {"mae": np.mean(abs(errors)), "rmse": np.sqrt(np.mean(errors**2))}

    return {"channel": pair(z - y), "hold": pair(h - y)}


def bound(z, y, h, limits):
    lo, hi = limits
    if not 0 < lo <= hi:
        raise ValueError("Scale range")
    a = np.mean(y * y - (y - h) ** 2)
    b = -2 * np.mean(z * y)
    c = np.mean(z * z)
    points = [lo, hi]
    if a and lo < -b / (2 * a) < hi:
        points.append(-b / (2 * a))
    mse = np.array([c + x * (b + a * x) for x in points])
    # Absolute error is linear between the model-to-observation ratios.
    # Sum each piece on both sides of its ordered break in O(n log n).
    # Zero optical readings have a constant absolute error and no finite breakpoint.
    ratios = np.divide(z, y, out=np.full(len(y), np.inf), where=y > 0)
    order = np.argsort(ratios)
    r = ratios[order]
    ticks = np.unique(np.r_[lo, r[(r > lo) & (r < hi)], hi])
    which = np.searchsorted(r, ticks, side="right")

    def difference(v):
        s = np.r_[0.0, np.cumsum(v[order])]
        return 2 * s[which] - s[-1]

    mae = (ticks * difference(y) - difference(z)) / len(z) - ticks * np.mean(abs(y - h))
    out = {}
    for metric, values, knots in (("mse", mse, np.array(points)), ("mae", mae, ticks)):
        ix = [int(np.argmin(values)), int(np.argmax(values))]
        predicted = values[ix]
        # Check every reported extremum by direct paired evaluation.
        for k, v in zip(knots[ix], predicted, strict=True):
            d = z - k * y
            e = k * (h - y)
            expected = np.mean(abs(d) - abs(e) if metric == "mae" else d * d - e * e)
            np.testing.assert_allclose(v, expected, atol=1.0e-8, rtol=1.0e-9)
        out[metric] = {
            "range": predicted.tolist(),
            "factors": knots[ix].tolist(),
            "reversal": bool(predicted[0] < -1.0e-10 and predicted[1] > 1.0e-10),
        }
    out["winner"] = (
        "channel"
        if max(mse.max(), mae.max()) < -1e-10
        else "hold"
        if min(mse.min(), mae.min()) > 1e-10
        else "uncertain"
    )
    return out


def assess(z, y, h, scenario):
    out = {"count": len(y)}
    if not len(y):
        return out
    out["nominal"] = nominal(z, y, h)
    reference = bound(z, y, h, (1.0, 1.0))
    out["original"] = reference["winner"]
    for name, power in (("mae", 1), ("rmse", 2)):
        baseline = out["nominal"]
        difference = (
            baseline["channel"][name] ** power - baseline["hold"][name] ** power
        )
        np.testing.assert_allclose(
            difference,
            reference["mae" if power == 1 else "mse"]["range"],
            atol=1.0e-8,
            rtol=1.0e-9,
        )
    for test in ("central", "extent"):
        if test in scenario:
            out[test] = bound(z, y, h, scenario[test])
    return out


def case(z, ticks, proxy, site, issue):
    conf = scales(site, issue)
    prior = np.flatnonzero(np.isfinite(proxy[:100]))
    y = proxy[100:]
    valid = np.isfinite(y)
    result = {
        "paired": int(valid.sum()) if len(prior) else 0,
        "future": int(valid.sum()),
        "valid_prior": len(prior),
        "ratios": conf,
        "tests": {},
    }
    if not len(prior) or not valid.any():
        return result
    h = proxy[prior[-1]]
    result["held_age_minutes"] = int((issue - ticks[prior[-1]]) // 60)
    sparse = valid.copy()
    sparse[np.nanargmax(y)] = False
    first = ticks[100:] <= issue + 7 * 86400
    for name, mask in (
        ("all", valid),
        ("week1", valid & first),
        ("week2", valid & ~first),
        ("omit_largest", sparse),
    ):
        result["tests"][name] = assess(z[mask], y[mask], h, conf)
    for key in ("central", "extent"):
        winners = {
            t[key]["winner"] if key in t else None for t in result["tests"].values()
        }
        primary = result["tests"]["all"]["original"]
        result[key + "_stable"] = primary if winners == {primary} else "uncertain"
    return result


def run(obs, model):
    with patch.object(analyze, "DATES", replay.DATES):
        inputs = {(d, s): x for d, s, x in observations(obs)}
    ref = json.loads(replay.REFERENCE.read_bytes())["inputs"]
    result = {}
    for d in replay.DATES:
        info = json.loads((model / f"{d}-both.json").read_bytes())
        if (
            info["source"] != ref[d]["input_sha256"]
            or info["water"] != ref[d]["water_sha256"]
            or info["channel_hash"] != ref[d]["sediment"]["channel_sha256"]
            or info["closure"]["relative_error"] > 1.0e-7
        ):
            raise ValueError("Control mismatch")
        with np.load(model / f"{d}-both.npz") as z:
            if z["sites"].tolist() != list(SPECS):
                raise ValueError("Changed stations")
            for j, s in enumerate(SPECS):
                ts, _, proxy, _, _ = inputs[d, s]
                np.testing.assert_array_equal(z["times"], ts[100:])
                result[d + "-" + s] = case(
                    z["ssc"][:, j].astype(float), ts, proxy, s, ref[d]["issue"]
                )
    summary = {
        "matched_quarters": sum(r["paired"] for r in result.values()),
        "full_quarters": sum(r["future"] for r in result.values()),
    }
    for k in ("original", "central", "extent"):
        supported = [r for r in result.values() if r["paired"]]
        if k == "original":
            summary[k] = Counter(r["tests"]["all"]["original"] for r in supported)
        else:
            summary[k] = Counter(r["tests"]["all"][k]["winner"] for r in supported)
            summary[k + "_stable"] = Counter(r[k + "_stable"] for r in supported)
    return {"summary": summary, "comparison": result}


if __name__ == "__main__":
    result = run(*map(Path, sys.argv[1:3]))
    payload = (
        json.dumps(result, allow_nan=False, indent=2, default=lambda x: x.item()) + "\n"
    )
    with Path(sys.argv[3]).open("x") as f:
        f.write(payload)
    print(result["summary"])
    for label, r in result["comparison"].items():
        if not r["paired"]:
            continue
        a = r["tests"]["all"]
        print(
            label,
            a["original"],
            a["central"]["winner"],
            r["central_stable"],
            r["extent_stable"],
        )
