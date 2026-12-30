"""Delta headwater fallback experiment. Feed pure code a read-only list of scoped discharge."""

from __future__ import annotations

import sys
import tomllib
from contextlib import closing
from dataclasses import dataclass
from pathlib import Path

import numpy as np
from arrival_cases import Missing, prepare, score
from challenge import bound, instability
from duration import classify
from fdmr_plugins.river_routing.calibration import running_mean
from fdmr_runner import delta
from fdmr_store import Value
from finite_boundary import delays, weights
from ledger_cases import receipt, transit
from receipts import save
from source_case import HORIZON, PREFIX, REGION, connect, frame, issues, load_window
from split_paths import FIXED

STEP = 900
ORIGIN = 4 * PREFIX
AHEAD = 4 * HORIZON
N = ORIGIN + AHEAD + 1
START = ORIGIN + 1
AGES = (1, 0, 3, 6, 12, 24)
SITES = {"vernalis": "11303500", "freeport": "11447650"}
LABELS = ("fixed", "inverse", "plateau")
GROUPS = {
    "first": (0, 96),
    "week1": (0, 672),
    "week2": (672, AHEAD),
    "full": (0, AHEAD),
}


class Sealed:
    """Supports only the intended discharge selection without any persistent store."""

    def __init__(self, t0, key, history):
        self.key = key
        self.end = t0 + STEP * (len(history) - 1)
        self.points = [
            Value(t0 + i * STEP, float(q))
            for i, q in enumerate(history)
            if np.isfinite(q)
        ]

    def values(self, source, site, parameter, t0, end, present=False):
        if (source, site, parameter, present) != (
            "usgs",
            self.key,
            "discharge",
            True,
        ) or end > self.end + 1:
            raise ValueError("Attempted access outside the prefix")
        return [v for v in self.points if t0 <= v.t < end]


@dataclass(frozen=True)
class Anchor:
    held: float
    time: int
    width: int
    how: str


def sources():
    cfg = tomllib.loads((REGION / "dsm2.toml").read_text())
    feeds = {
        v["site"]: v
        for v in cfg["live"]
        if v.get("site") in SITES.values() and v.get("parameter") == "discharge"
    }
    if (
        feeds[SITES["freeport"]]["average_h"] != 25
        or feeds[SITES["vernalis"]].get("average_h")
        or delta.STEP != STEP
    ):
        raise ValueError("Different boundary semantics")
    return feeds


def fallback(feed, t, prefix):
    """Use the operational hold branch offline, then check against its actual supporting samples."""
    t0 = t - ORIGIN * STEP
    db = Sealed(t0, feed["site"], prefix)
    rates, how = delta.carried_on(db, feed, t0, N, db.end, False)
    if "held" not in how:
        raise ValueError("Unplanned model branch")
    observed = delta.grid(db, feed, t0, N, cutoff=db.end)[: len(prefix)]
    last = max(i for i, m in enumerate(observed) if m is not None)
    w = int(feed.get("average_h", 0) * 4) or 1
    usable = running_mean(observed[: last + 1], w)
    j = max(i for i, v in enumerate(usable) if v is not None)
    selected = [x for x in observed[j - w // 2 : j - w // 2 + w] if x is not None]
    if len(selected) < 0.8 * w or not np.allclose(
        rates[START:], np.mean(selected), rtol=1.0e-11, atol=1.0e-10
    ):
        raise ArithmeticError("Fallback mismatch")
    return Anchor(float(rates[-1]), j, w, how)


def centered(q, width):
    if width == 1:
        return q.copy()
    out = np.full(len(q), np.nan)
    x = np.convolve(q, np.ones(width) / width, "valid")
    j = width // 2
    out[j : j + len(x)] = x
    return out


def verifying(obs, width):
    clean = obs.copy()
    clean[:START] = np.nan
    return centered(clean, width)[START:]


def limited_history(data, last):
    values = data[: last + 1].copy()
    prev = -13
    for i, x in enumerate(values):
        if np.isfinite(x):
            prev = i
        elif i - prev <= 12:
            values[i] = values[prev]
    if not np.isfinite(values[-1]):
        raise Missing("missing intake")
    return values


def projected(history, w, lags, persist):
    """Return the boundary toward flow already arriving, preserving the pulse history exactly."""
    prior = sum(
        weight * transit(history, lag)[0][-1]
        for lag, weight in zip(lags, w, strict=True)
        if weight > 0
    )
    if not np.isfinite(prior):
        raise Missing("unobserved arriving history")
    scale = max(4.0, w @ lags)
    time = np.arange(1, N - len(history) + 1)
    extension = prior + (history[-1] - prior) * (
        persist + (1 - persist) * np.exp(-time / scale)
    )
    return np.r_[history, extension]


def travel(p, prefix, w, clocks, fractions):
    u = np.zeros(N)
    a = np.zeros(N)
    storage = np.zeros(N + 1)
    for key in p.u:
        h = limited_history(prefix[key], p.cutoff * 4)
        lags = np.array([4.0 * clock[key] for clock in clocks])
        q = projected(h, w, lags, fractions[key])
        u += q
        for coef, lag in zip(w, lags, strict=True):
            if coef <= 0:
                continue
            rate, S = transit(q, lag)
            a += coef * rate
            storage += coef * S
    return u, a, storage


def apply(anchor, u, a, storage):
    signal = centered(a, anchor.width)
    usable = np.arange(
        START + (anchor.width // 2), N - (anchor.width - 1 - anchor.width // 2)
    )
    # A complete verification window must contain future samples only.
    if not (
        np.isfinite(signal[anchor.time])
        and np.isfinite(signal[usable]).all()
        and np.isfinite(storage[START:]).all()
        and np.isfinite(u[START:]).all()
    ):
        raise Missing("arrival or prior mean unavailable")
    offset = anchor.held - signal[anchor.time]
    raw = u[usable]
    dv = np.diff(storage)[usable]
    filter_effect = signal[usable] - a[usable]
    fore = signal[usable] + offset
    error = np.sum(abs(raw + offset + filter_effect - dv - fore)) / max(
        1.0, np.sum(abs(raw)) + np.sum(abs(fore))
    )
    if error > 1.0e-9:
        raise ArithmeticError("Projected water not accounted for")
    factor = STEP / 1.0e6
    values = np.full(AHEAD, np.nan)
    values[usable - START] = fore
    return values, {
        "quarters": len(usable),
        "incoming": np.sum(raw) * factor,
        "storage_change": np.sum(dv) * factor,
        "lateral": offset * len(raw) * factor,
        "filter": np.sum(filter_effect) * factor,
        "delivered": np.sum(fore) * factor,
        "closure": error,
        "min_rate": np.min(fore),
    }


def forecast(name, r, t, age, prefix, feed):
    last = ORIGIN - age * 4
    if any(len(z) != last + 1 for z in prefix.values()):
        raise ValueError("Unsliced inlet history")
    anchor = fallback(feed, t, prefix[r["target"]])
    hold = np.full(AHEAD, anchor.held)
    pred = {"hold": hold}
    budgets = {}
    reasons = {}
    try:
        p = prepare(name, r, {s: v[::4] for s, v in prefix.items()}, age)
        clocks = delays(p)
        w, info = weights(p, clocks)
    except Missing as exc:
        info = {"defaulted": str(exc)}
        reasons = {k: str(exc) for k in LABELS}
        pred.update({k: hold.copy() for k in LABELS})
    else:
        for k in LABELS:
            fractions = classify(p, "plateau" if k == "plateau" else "transit")
            try:
                flow = travel(
                    p, prefix, FIXED if k == "fixed" else w, clocks, fractions
                )
                pred[k], budgets[k] = apply(anchor, *flow)
            except Missing as exc:
                pred[k] = hold.copy()
                reasons[k] = str(exc)
    meta = {
        "method": anchor.how,
        "age_steps": ORIGIN - anchor.time,
        "width": anchor.width,
        "inference": info,
        "fallback": reasons,
        "budget_Mm3": budgets,
    }
    return pred, meta


def metrics(obs, forecast):
    targets = obs.copy()
    rows = {}
    for method, values in forecast.items():
        if not np.isfinite(values[np.isfinite(targets)]).all():
            raise ArithmeticError("Different valid hours")
        row = {}
        for k, (a, b) in GROUPS.items():
            row[k] = score(targets[a:b], values[a:b])
            row[k]["sensitivity"] = instability(
                targets[a:b], forecast["hold"][a:b], values[a:b]
            )
        row["daily"] = [
            score(targets[i : i + 96], values[i : i + 96]) for i in range(0, AHEAD, 96)
        ]
        rows[method] = row
    return rows


def pooled(items, key):
    return np.sqrt(
        sum(v["n"] * v[key] ** 2 for v in items if v["n"]) / sum(v["n"] for v in items)
    )


def merge(cases):
    aggregate = {}
    for span in GROUPS:
        results = {}
        for k in ("hold", *LABELS):
            rows = [z["metrics"][k][span] for z in cases.values()]
            refs = [z["metrics"]["hold"][span] for z in cases.values()]
            n = sum(z["n"] for z in rows)
            rmse = pooled(rows, "rmse")
            h = pooled(refs, "rmse")
            results[k] = {
                "hours": n / 4,
                "rmse": rmse,
                "gain": 100 * (1 - rmse / h),
                "bias": sum(z["n"] * z["bias"] for z in rows if z["n"]) / n,
                "mae": sum(z["n"] * z["mae"] for z in rows if z["n"]) / n,
                "wins": sum(
                    z["n"] > 0 and z["rmse"] < b["rmse"]
                    for z, b in zip(rows, refs, strict=True)
                ),
                "supported": sum(z["n"] > 0 for z in rows),
                "fallback": sum(k in z["source"]["fallback"] for z in cases.values()),
                "error_band": bound(np.sum([z["sensitivity"] for z in rows], axis=0)),
            }
        aggregate[span] = results
    return aggregate


def qualifies(scores, k):
    for name in SITES:
        for span in ("first", "full"):
            for age in AGES:
                z = scores[name][str(age)][span][k]
                if z["gain"] <= 0 or z["supported"] < 7 or z["fallback"]:
                    return False
                if age == 1 and (
                    z["wins"] < 5
                    or z["gain"] < 1
                    or not z["error_band"]["independent"]["wins_at_5"]
                ):
                    return False
    return True


def evaluate(path):
    meta = receipt()
    feeds = sources()
    measurements = {}
    with closing(connect(Path(path))) as db:
        for day, t in issues().items():
            measurements[day] = frame(load_window(db, day, receipt=meta), t, STEP)
    tests = {}
    scores = {}
    for name, site in SITES.items():
        r = meta["network"]["routes"][name]
        if r["target"] != site:
            raise ValueError("Site changed")
        tests[name] = {}
        scores[name] = {}
        for age in AGES:
            cases = {}
            for day, t in issues().items():
                obs = measurements[day]
                prefix = {
                    s: obs[s][: ORIGIN - age * 4 + 1].copy()
                    for s in (site, *r["dist_m"])
                }
                pred, info = forecast(name, r, t, age, prefix, feeds[site])
                targets = verifying(obs[site], info["width"])
                cases[day] = {"metrics": metrics(targets, pred), "source": info}
            tests[name][str(age)] = cases
            scores[name][str(age)] = merge(cases)
    return {
        "pass": {k: qualifies(scores, k) for k in LABELS},
        "scores": scores,
        "cases": tests,
    }


if __name__ == "__main__":
    result = evaluate(sys.argv[1])
    save(result, sys.argv[2])
    print(result["pass"])
    for name, ages in result["scores"].items():
        for age, sc in ages.items():
            print(
                name,
                age,
                *[
                    (
                        span,
                        row["hold"]["hours"],
                        round(float(row["hold"]["rmse"]), 3),
                        [
                            (
                                round(float(row[k]["gain"]), 2),
                                int(row[k]["wins"]),
                                int(row[k]["fallback"]),
                            )
                            for k in LABELS
                        ],
                    )
                    for span, row in sc.items()
                    if span in ("first", "full")
                ],
            )
