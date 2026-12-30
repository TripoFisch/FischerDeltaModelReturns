"""Forecast a two-sensor source from measured history and modeled water only."""

import json
import pickle
import sqlite3
import sys
from contextlib import closing
from pathlib import Path

import check
import numpy as np
import ocean
import prior
import replay
from fdmr_plugins.dsm2 import operated_quality as oq

DAY = 86400
DEPTHS = ("upper", "lower")
TRIALS = ("pulse", "wake", "vertical")
MEAN = "mean"
WINDOW = 25 * 3600


def pairs(path, start, end, asof=None):
    kept = []
    details = {}
    with closing(
        sqlite3.connect(path.resolve().as_uri() + "?mode=ro&immutable=1", uri=True)
    ) as db:
        for depth in DEPTHS:
            values = {}
            late, flagged, bad = 0, 0, 0
            for t, v, flag, receipt in db.execute(
                """SELECT o.t,o.value,o.qualifier,o.fetched_at FROM obs o JOIN series s ON o.series_id=s.id
                   WHERE s.source='usgs' AND s.site='11455780' AND s.parameter=?
                   AND s.unit='mg/L' AND o.t BETWEEN ? AND ? ORDER BY o.t""",
                ("suspended_sediment_" + depth, start, end),
            ):
                if asof is not None and (receipt is None or receipt > asof):
                    late += 1
                    continue
                if t % 900 or v is None or not np.isfinite(v) or v < 0:
                    bad += 1
                    continue
                if t in values:
                    raise ValueError("Duplicate quarter")
                # USGS qualifiers are retained, including provisional data.
                flagged += int(bool((flag or "").strip()))
                values[t] = v
            kept.append(values)
            details[depth] = {
                "valid": len(values),
                "with_qualifier": flagged,
                "late_or_missing_receipt": late,
                "invalid": bad,
            }
    times = np.array(sorted(kept[0].keys() & kept[1].keys()), dtype=int)
    x = np.array([[a[t] for a in kept] for t in times], dtype=float).reshape(-1, 2)
    return times, x, details


def support(times, issue):
    if (
        np.any(times > issue)
        or np.any(times < issue - 7 * DAY)
        or np.any(np.diff(times) <= 0)
    ):
        raise ValueError("Training outside issue window")
    recent = int(sum(times > issue - WINDOW))
    gap = int(np.diff(np.r_[times, issue]).max()) if len(times) else None
    return {
        "pairs": len(times),
        "latest_25h": recent,
        "largest_gap_seconds": gap,
        "eligible": bool(len(times) >= 384 and recent >= 64 and gap <= 6 * 3600),
    }


def load(water, d):
    if d not in replay.DATES:
        raise ValueError("Unsupported start")
    ref = json.loads(replay.REFERENCE.read_bytes())["inputs"][d]
    folder = water if d == "11-19" else water / d
    data_path = folder / "wired" / oq.INPUT
    hydraulic = folder / "network.pickle"
    if (
        replay.digest(hydraulic) != ref["water_sha256"]
        or replay.digest(data_path) != ref["input_sha256"]
    ):
        raise ValueError("Changed data receipt")
    with hydraulic.open("rb") as f:
        g, w, _, _ = pickle.load(f)
    clock = oq.clock_of(g, w)
    assert np.all(np.diff(clock) == 300) and clock[-1] == ref["last"]
    (node,) = g.net.boundary_nodes
    flow = ocean.net_influx(g, w, node)
    data = json.loads(data_path.read_bytes())
    issue = data["issue"]
    assert issue == ref["issue"] and issue in clock
    sea = data["ssc"]["sea"]
    start = data["start"]
    baseline = np.interp(clock, np.arange(len(sea)) * data["step"] + start, sea)
    assert len(np.unique(baseline[(clock > issue) & (clock % 900 == 0)])) == 1
    return issue, clock, flow, baseline


def memory(work, period):
    value = np.empty_like(work)
    value[0] = work[0]
    f = -np.expm1(-300.0 / period)
    for i in range(1, len(value)):
        value[i] = value[i - 1] + f * (work[i] - value[i - 1])
    return value


def excursions(feature, target, times, issue, idx, future):
    x = feature[idx]
    recent = times > issue - WINDOW
    blocks = (issue - times) // WINDOW
    xx = []
    yy = []
    for k in np.unique(blocks):
        ix = (blocks == k) & (idx >= 12)
        if ix.sum() >= 24:
            xx.append(x[ix] - x[ix].mean(axis=0))
            yy.append(target[ix] - target[ix].mean(axis=0))
    design = np.vstack(xx)
    scale = np.std(design, axis=0)
    if np.any(scale <= 0):
        raise ValueError("Degenerate fit")
    coef, _, rank, _ = np.linalg.lstsq(design / scale, np.vstack(yy), rcond=None)
    if rank != design.shape[1]:
        raise ValueError("Rank deficiency")
    return ((feature[future] - x[recent].mean(axis=0)) / scale) @ coef


def forecast(inputs, times, values):
    """No verification measurements or receipt-clock callbacks in this function."""
    issue, clock, flow, baseline = inputs
    if not support(times, issue)["eligible"] or values.shape != (len(times), 2):
        raise ValueError("Unsupported training")
    start = np.searchsorted(clock, issue, side="right")
    idx = np.searchsorted(clock, times)
    np.testing.assert_array_equal(clock[idx], times)
    future = np.arange(start, len(clock))
    level = values[times > issue - WINDOW].mean(axis=0)
    center = values.mean(axis=1, keepdims=True)
    delta = (values[:, 1] - values[:, 0])[:, None]
    pulse = np.column_stack(
        [flow, np.r_[np.zeros(12), flow[12:] - flow[:-12]], flow**2]
    )
    work = abs(flow) ** 3
    wake = np.column_stack([pulse, memory(work, 745 * 60 / (2 * np.pi))])
    deep = np.column_stack([pulse, memory(work, (71 - 19) * 0.3048 / 0.00025)])

    def change(feature, target):
        return excursions(feature, target, times, issue, idx, future)

    pair = change(pulse, center)
    diff = change(deep, delta) / 2
    shape = (len(future), 2)
    raw = {
        "archive": np.repeat(baseline[future, None], 2, axis=1),
        "last": np.broadcast_to(values[-1], shape),
        "daily": np.broadcast_to(level, shape),
        "pulse": level + change(pulse, values),
        "wake": level + change(wake, values),
        "vertical": level + np.hstack([pair - diff, pair + diff]),
    }
    # Diagnostic reproduction of the previous method only where its original
    # coverage gate holds. Interpolate its training, never verification.
    if (
        len(times) > 0.9 * 672
        and times[0] == issue - 7 * DAY
        and times[-1] == issue
        and clock[0] == times[0]
        and np.max(np.diff(times)) <= 21600
    ):
        old = ocean.construct(np.interp(clock[:start], times, center[:, 0]), flow, 300)[
            "anomaly"
        ]
        if old.min() >= 0:
            raw["prior_anomaly"] = np.repeat(old[:, None], 2, axis=1)
    return (
        {k: np.maximum(0, v) for k, v in raw.items()},
        {k: int((v < 0).sum()) for k, v in raw.items()},
    )


def stats(model, obs, flow):
    result = {}
    for j, name in enumerate((*DEPTHS, MEAN)):
        a, b = (
            (model[:, j], obs[:, j])
            if name != MEAN
            else (model.mean(axis=1), obs.mean(axis=1))
        )
        err = a - b
        load = np.sum(abs(flow) * b)
        result[name] = {
            "mae": np.mean(abs(err)),
            "rmse": np.sqrt(np.mean(err**2)),
            "bias": np.mean(err),
            "flow_weighted_mae": np.average(abs(err), weights=abs(flow)),
            "relative_load_bias": np.sum(abs(flow) * err) / load if load > 0 else None,
            "absolute_load_error_kg": np.sum(abs(flow) * abs(err)) * 900 / 1000,
        }
    return result


def verify(inputs, pred, t, y):
    issue, clock, q, _ = inputs
    start = np.searchsorted(clock, issue, side="right")
    ix = np.searchsorted(clock, t)
    np.testing.assert_array_equal(clock[ix], t)
    if np.any(t <= issue):
        raise ValueError("Leak from earlier observations")
    flow = q[ix]
    result = {}
    for part, keep in (
        ("all", flow != 0),
        ("incoming", flow > 0),
        ("outgoing", flow < 0),
        ("early", (flow > 0) & (t <= issue + 7 * DAY)),
        ("late", (flow > 0) & (t > issue + 7 * DAY)),
    ):
        if not keep.any():
            raise ValueError("No pairs in " + part)
        result[part] = {
            "n": int(keep.sum()),
            "mae_depth_gap": np.mean(abs(y[keep, 0] - y[keep, 1])),
            "scores": {
                k: stats(a[ix[keep] - start], y[keep], flow[keep])
                for k, a in pred.items()
            },
        }
    x = result["incoming"]["scores"]
    passes = {}
    for name in TRIALS:
        a = all(
            x[name][MEAN][k] < x[b][MEAN][k]
            for b in ("archive", "last", "daily")
            for k in ("mae", "rmse")
        )
        b = all(x[name][s]["rmse"] <= 1.01 * x["daily"][s]["rmse"] for s in DEPTHS)
        passes[name] = {"paired": a, "depths": b, "passes": a and b}
    return {"periods": result, "guards": passes}


def run(water, archive, backfill):
    if prior.sha(archive) != prior.ARCHIVE or check.sha(backfill) != check.SNAPSHOT:
        raise ValueError("Unknown archives")
    result = {
        "initial_archive": prior.ARCHIVE,
        "verification_archive": check.SNAPSHOT,
        "origins": {},
    }
    for d in replay.DATES:
        inputs = load(water, d)
        issue, clock, _, _ = inputs
        test = backfill if d == "11-19" else archive
        record = result["origins"][d] = {}
        candidates = {}
        for case, asof in (("collected", None), ("received", issue)):
            t0, y0, details = pairs(archive, issue - 7 * DAY, issue, asof)
            available = support(t0, issue)
            record[case] = {"support": available, "quality": details}
            if available["eligible"]:
                estimates, clipped = forecast(inputs, t0, y0)
                candidates[case] = estimates
                record[case]["clipped_depth_steps"] = clipped
        # Fetch verification data only after both frozen forecast attempts.
        t, y, quality = pairs(test, issue + 1, int(clock[-1]))
        record["test"] = {
            "quality": quality,
            "n": len(t),
            "possible": int((clock[-1] - issue) // 900),
        }
        if len(t) < 0.75 * record["test"]["possible"]:
            record["test"]["reason"] = "Insufficient verification support"
            continue
        for case, values in candidates.items():
            record[case].update(verify(inputs, values, t, y))
    return result


if __name__ == "__main__":
    result = run(*map(Path, sys.argv[1:4]))
    Path(sys.argv[4]).write_text(json.dumps(result, indent=2, allow_nan=False) + "\n")
    for date, record in result["origins"].items():
        print(date, record["test"]["n"])
        for c in ("collected", "received"):
            row = record[c]
            print(c, row["support"])
            if "periods" in row:
                scores = row["periods"]["incoming"]["scores"]
                for key, v in scores.items():
                    print(
                        key,
                        *[
                            round(v[a][k], 2)
                            for a, k in (
                                ("mean", "mae"),
                                ("mean", "rmse"),
                                ("upper", "rmse"),
                                ("lower", "rmse"),
                            )
                        ],
                    )
