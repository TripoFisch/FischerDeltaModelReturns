"""Paired missing-history and sensor sensitivity. These use measured times only."""

import json
import sys
from pathlib import Path

import benicia as b
import numpy as np
import replay


def scenarios(issue, times, values):
    yield "nominal", times, values
    for h in (2, 4, 6, 8):
        ix = times <= issue - h * 3600
        yield "delay_" + str(h), times[ix], values[ix]
    missing = (times <= issue - 16 * 3600) | (times > issue - 12 * 3600)
    yield "block", times[missing], values[missing]
    ix = (np.arange(len(times)) % 4) != 3
    yield "thin", times[ix], values[ix]
    for i, name in enumerate(b.DEPTHS):
        for drift in (0.9, 1.1):
            y = values.copy()
            y[:, i] *= drift
            yield name + "_" + str(drift), times, y


def forecasts(inputs, times, values):
    issue = inputs[0]
    pending = {}
    for key, t, y in scenarios(issue, times, values):
        support = b.support(t, issue)
        record = pending[key] = {"support": support}
        if not support["eligible"]:
            continue
        raw, clipped = b.forecast(inputs, t, y)
        record["clipped"] = clipped["wake"]
        if clipped["wake"]:
            continue
        record["prepared"] = {k: raw[k] for k in ("last", "daily", "wake")}
    return pending


def paired(e, obs):
    return {"mae": np.mean(abs(e - obs)), "rmse": np.sqrt(np.mean((e - obs) ** 2))}


def resample(times, y, base, wake, rng):
    ident, group = np.unique(times // b.WINDOW, return_inverse=True)
    choices = rng.integers(len(ident), size=(4000, len(ident)))
    actual = y.mean(axis=1)
    n = np.bincount(group)[choices].sum(axis=1)
    errors = []
    for model in (base, wake):
        e = model.mean(axis=1) - actual
        mae = np.bincount(group, weights=abs(e))[choices].sum(axis=1) / n
        rmse = np.sqrt(np.bincount(group, weights=e**2)[choices].sum(axis=1) / n)
        errors.append(np.array([mae, rmse]))
    delta = errors[1] - errors[0]
    return {
        "blocks": len(ident),
        "interval": {
            k: np.percentile(v, [2.5, 97.5]).tolist()
            for k, v in zip(("mae", "rmse"), delta, strict=True)
        },
    }


def verify(inputs, rows, t, y, rng):
    issue, clock, q, _ = inputs
    idx = np.searchsorted(clock, t)
    np.testing.assert_array_equal(clock[idx], t)
    if np.any(t <= issue):
        raise ValueError("Verification at or before issue")
    incoming = q[idx] > 0
    ix = idx[incoming] - np.searchsorted(clock, issue, side="right")
    obs = y[incoming]
    for key, row in rows.items():
        if "prepared" not in row:
            continue
        p = {name: v[ix] for name, v in row.pop("prepared").items()}
        results = row["weight_lower"] = {}
        height = [
            np.sqrt(np.mean((p[k] - obs) ** 2, axis=0)) for k in ("daily", "wake")
        ]
        row["depth_rmse"] = {"daily": height[0].tolist(), "wake": height[1].tolist()}
        for lower in (0.25, 0.5, 0.75):
            weights = np.array([1 - lower, lower])
            scores = {k: paired(v @ weights, obs @ weights) for k, v in p.items()}
            guard = all(
                scores["wake"][m] < scores[name][m]
                for m in ("rmse", "mae")
                for name in ("daily", "last")
            )
            results[str(lower)] = {
                "scores": scores,
                "beats_holds": bool(guard),
                "passes": bool(guard and np.all(height[1] <= 1.01 * height[0])),
            }
        if key == "nominal":
            row["block_check"] = resample(
                t[incoming] - issue - 1, obs, p["daily"], p["wake"], rng
            )
    return rows


def run(water, archive, backfill):
    if (
        b.prior.sha(archive) != b.prior.ARCHIVE
        or b.check.sha(backfill) != b.check.SNAPSHOT
    ):
        raise ValueError("Unpinned inputs")
    out = {}
    rng = np.random.default_rng(20261230)
    for d in replay.DATES:
        inputs = b.load(water, d)
        issue, clock, _, _ = inputs
        t0, y0, _ = b.pairs(archive, issue - 7 * b.DAY, issue)
        rows = forecasts(inputs, t0, y0)
        t, y, _ = b.pairs(
            backfill if d == "11-19" else archive, issue + 1, int(clock[-1])
        )
        out[d] = verify(inputs, rows, t, y, rng)
    return out


if __name__ == "__main__":
    data = run(*map(Path, sys.argv[1:4]))
    Path(sys.argv[4]).write_text(json.dumps(data, indent=2, allow_nan=False) + "\n")
    for d, record in data.items():
        print(d, record["nominal"]["block_check"])
        print("ineligible", [k for k, v in record.items() if "weight_lower" not in v])
        flags = {
            k: [w for w, x in v.get("weight_lower", {}).items() if not x["passes"]]
            for k, v in record.items()
        }
        print("losses", {k: x for k, x in flags.items() if x})
