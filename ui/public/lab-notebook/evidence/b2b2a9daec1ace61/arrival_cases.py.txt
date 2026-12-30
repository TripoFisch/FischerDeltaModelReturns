"""Shared clean-room comparisons for timestamp-limited arrival experiments."""

from __future__ import annotations

from collections import Counter
from contextlib import closing
from dataclasses import dataclass
from pathlib import Path

import numpy as np
from ledger_cases import receipt, transit
from source_case import HORIZON, HOUR, PREFIX, connect, frame, issues, load_window

PRIMARY = ("colusa", "marysville", "ripon", "stevinson")
SUPPLEMENT = ("whole_san_joaquin", "freeport")
BEYOND = PREFIX + 1
END = BEYOND + HORIZON
SLICES = {
    "six": (0, 6),
    "first": (0, 24),
    "middle": (24, 168),
    "late": (168, 336),
    "full": (0, 336),
}


class Missing(Exception):
    """A documented support failure. Never used for numerical failures."""


@dataclass(frozen=True)
class Prefix:
    name: str
    age: int
    route: dict
    u: dict[str, np.ndarray]
    y: np.ndarray
    signed: bool

    @property
    def cutoff(self):
        return PREFIX - self.age


def past(z, cutoff, extend=False, limit=3):
    """Bounded forward hold inside history. No values after cutoff enter the function."""
    if len(z) != cutoff + 1 or cutoff < 72:
        raise ValueError("Incorrect observation clock")
    q = z.astype(float, copy=True)
    last = -limit - 1
    for i, v in enumerate(q):
        if np.isfinite(v):
            last = i
        elif i - last <= limit:
            q[i] = q[last]
    if not np.isfinite(q[-1]):
        raise Missing("stale at cutoff")
    return np.r_[q, np.full(END - len(q), q[-1])] if extend else q


def prepare(name, route, q, age=1):
    if not 0 <= age <= 72:
        raise ValueError("Invalid reporting lag")
    last = PREFIX - age

    def select(k):
        if k not in q:
            raise ValueError("Unknown source")
        return q[k][: last + 1]

    y = past(select(route["target"]), last)
    u = {k: past(select(k), last, True) for k in route["dist_m"]}
    return Prefix(name, age, route, u, y, name == "freeport")


@dataclass(frozen=True)
class Arrival:
    a: np.ndarray
    incoming: np.ndarray
    storage: np.ndarray
    closure: float


def close(a, incoming, storage):
    if len(a) != END or len(incoming) != END or len(storage) != END + 1:
        raise ValueError("Incorrect inventory clock")
    stored = storage[BEYOND:]
    dy = np.diff(stored)
    rate = incoming[BEYOND:] - a[BEYOND:]
    if not np.all(np.isfinite(np.r_[stored, dy, rate])):
        raise Missing("unknown initial volume")
    scale = max(1.0, np.sum(np.abs(incoming[BEYOND:])) + np.sum(np.abs(a[BEYOND:])))
    error = np.sum(np.abs(rate - dy)) / scale
    if error > 1.0e-9:
        raise ValueError("Routing failed to conserve water")
    return Arrival(a, incoming, storage, float(error))


def routed(p, delays=None):
    if delays is None:
        delays = {k: d / HOUR for k, d in p.route["dist_m"].items()}
    if set(delays) != set(p.u):
        raise ValueError("Not routing every inflow once")
    parts = [transit(q, delays[k]) for k, q in p.u.items()]
    return close(sum(a for a, _ in parts), sum(p.u.values()), sum(s for _, s in parts))


def paired(p, arr, n=72, min_pairs=48):
    a = arr.a[p.cutoff + 1 - n : p.cutoff + 1]
    y = p.y[-n:]
    good = np.isfinite(a) & np.isfinite(y)
    if not good[-1]:
        raise Missing("missing paired anchor")
    if good.sum() < min_pairs:
        raise Missing("short training history")
    return a[good], y[good]


@dataclass(frozen=True)
class Delivery:
    forecast: np.ndarray
    balance: dict


def package(p, arr, raw, diagnostic=None):
    """Represent each extrapolation by its exact implied additional signed water term."""
    y = np.asarray(raw, dtype=float)
    if y.shape != (HORIZON,) or not np.isfinite(y).all():
        raise ValueError("Nonfinite forecast")
    q = y if p.signed else np.maximum(y, 0.0)
    incoming = arr.incoming[BEYOND:]
    lateral = q - arr.a[BEYOND:]
    storage = arr.storage[BEYOND:]
    scale = max(1.0, np.sum(abs(q)) + np.sum(abs(incoming)) + np.sum(abs(lateral)))
    error = np.sum(abs(incoming + lateral - q - np.diff(storage))) / scale
    if error > 1.0e-9:
        raise ValueError("Residual water unaccounted")
    fact = HOUR / 1.0e6
    b = {
        "input": fact * incoming.sum(),
        "storage_change": fact * (storage[-1] - storage[0]),
        "gain": fact * np.maximum(0.0, lateral).sum(),
        "loss": -fact * np.minimum(0.0, lateral).sum(),
        "delivered": fact * q.sum(),
        "floor": fact * np.sum(q - y),
        "error": max(error, arr.closure),
    }
    if diagnostic is not None:
        b["details"] = diagnostic
    return Delivery(q, b)


def controls(p, arr=None):
    if arr is None:
        arr = routed(p)
    a, y = paired(p, arr)
    add = np.mean(y - a)
    anchor = y[-1] - a[-1]
    signal = arr.a[BEYOND:]
    ratio = np.mean(y) / np.mean(a) if np.mean(a) > 0 else None
    raw = {
        "hold": np.full(HORIZON, y[-1]),
        "route": signal,
        "add": signal + add,
        "ratio": signal * ratio if ratio is not None else signal + add,
        "anchor": signal + anchor,
    }
    return {k: package(p, arr, v) for k, v in raw.items()}


def score(obs, fore):
    ok = np.isfinite(obs)
    y = obs[ok]
    err = fore[ok] - y
    if not len(y):
        return {"n": 0}
    return {
        "n": len(y),
        "bias": err.mean(),
        "mae": np.abs(err).mean(),
        "rmse": np.sqrt(np.mean(err**2)),
        "rms_obs": np.sqrt(np.mean(y**2)),
    }


def verify(obs, forecasts):
    y = obs[BEYOND:]
    if len(y) != HORIZON:
        raise ValueError("Incomplete case clock")
    if np.isfinite(y).sum() < 252:
        raise Missing("insufficient verification hours")
    record = {}
    for k, item in forecasts.items():
        q = item.forecast
        scores = {span: score(y[a:b], q[a:b]) for span, (a, b) in SLICES.items()}
        daily = [score(y[i : i + 24], q[i : i + 24]) for i in range(0, HORIZON, 24)]
        scores["daily_rmse"] = [v.get("rmse") for v in daily]
        scores["daily_n"] = [v["n"] for v in daily]
        scores["balance_Mm3"] = item.balance
        record[k] = scores
    return record


def summarize(rows):
    """Pool eligible readings within each site, then weight sites equally."""
    valid = [v for v in rows if "missing" not in v]
    if not valid:
        return {"starts": 0}
    keys = list(valid[0])
    if any(set(v) != set(keys) for v in valid):
        raise ValueError("Different candidate support")
    result = {}
    for span in SLICES:
        ok = [v for v in valid if v["hold"][span]["n"] > 0]
        if not ok:
            continue
        data = {}
        for key in keys:
            r = [v[key][span] for v in ok]
            weights = np.array([v["n"] for v in r])

            def pooled(metric, values=r, w=weights):
                return np.sqrt(np.average([z[metric] ** 2 for z in values], weights=w))

            rmse = pooled("rmse")
            rms = pooled("rms_obs")
            data[key] = {
                "n": int(weights.sum()),
                "starts": len(r),
                "rmse": rmse,
                "rms_obs": rms,
                "normalized": rmse / rms if rms > 0 else None,
                "mean_start_rmse": np.mean([v["rmse"] for v in r]),
                "mae": np.average([v["mae"] for v in r], weights=weights),
                "bias": np.average([v["bias"] for v in r], weights=weights),
                "wins": sum(v[key][span]["rmse"] < v["hold"][span]["rmse"] for v in ok),
            }
        result[span] = data
    return {"starts": len(valid), "slices": result}


def group(stats, names):
    result = {}
    for span in SLICES:
        valid = [
            k
            for k in names
            if span in stats[k].get("slices", {})
            and stats[k]["slices"][span]["hold"]["normalized"] is not None
        ]
        if not valid:
            continue
        cols = stats[valid[0]]["slices"][span]
        values = {
            m: {k: stats[k]["slices"][span][m]["normalized"] for k in valid}
            for m in cols
        }
        means = {k: np.mean(list(v.values())) for k, v in values.items()}
        result[span] = {
            "sites": valid,
            "mean_relative_rmse": means,
            "gain_pct": {
                k: 100 * (1 - v / means["hold"]) if means["hold"] else None
                for k, v in means.items()
            },
            "sites_ahead": {
                m: sum(v[k] < values["hold"][k] for k in valid)
                for m, v in values.items()
            },
        }
    return result


def evaluate(path, method=controls, age=1):
    meta = receipt()
    routes = {k: r for k, r in meta["network"]["routes"].items() if meta["eligible"][k]}
    rows = {k: {} for k in routes}
    skipped = Counter()
    with closing(connect(Path(path))) as db:
        for day, t in issues().items():
            q = frame(load_window(db, day, receipt=meta), t)
            for k, r in routes.items():
                try:
                    p = prepare(k, r, q, age)
                    fore = method(p)
                    rows[k][day] = verify(q[r["target"]], fore)
                except Missing as exc:
                    rows[k][day] = {"missing": str(exc)}
                    skipped[str(exc)] += 1
    stats = {k: summarize(list(d.values())) for k, d in rows.items()}
    groups = {
        "primary": PRIMARY,
        "transfer": [k for k in routes if k not in PRIMARY + SUPPLEMENT],
        "separate": SUPPLEMENT,
    }
    return {
        "age": age,
        "skipped": skipped,
        "groups": {k: group(stats, v) for k, v in groups.items()},
        "stats": stats,
        "rows": rows,
    }


def display(data):
    print("Hours behind", data["age"], dict(data["skipped"]))
    for name, group_data in data["groups"].items():
        for span in ("six", "first", "late", "full"):
            if span in group_data:
                row = group_data[span]
                print(
                    name,
                    span,
                    [
                        (
                            m,
                            round(float(z), 2) if z is not None else None,
                            int(row["sites_ahead"][m]),
                        )
                        for m, z in row["gain_pct"].items()
                    ],
                )
    for k, v in data["stats"].items():
        if v["starts"]:
            print(
                k,
                v["starts"],
                *[
                    [round(float(y["rmse"]), 3) for y in v["slices"][span].values()]
                    for span in ("first", "full")
                    if span in v["slices"]
                ],
            )
