"""Historical snapshot chronology. No archived issue is implied or reconstituted."""

from __future__ import annotations

import sys
from contextlib import closing
from pathlib import Path

import numpy as np
from actual_hold import STEP, sources
from excursion_check import SITE, T
from ledger_cases import receipt
from phase_review import subset
from receipts import save
from source_case import HORIZON, HOUR, PREFIX, connect, epoch, issues

DAYKEY = "11-19"
BEGIN = issues()[DAYKEY]
END = BEGIN + HOUR * HORIZON
START = BEGIN - HOUR * PREFIX
DELAYS = (0, 15, 30, 60, 120)


def event_rows(op, ref):
    meta = receipt()
    with closing(connect(Path(op))) as db, closing(connect(Path(ref))) as other:
        a = subset(db, BEGIN, DAYKEY, [SITE], meta, "operating")[SITE]
        b = subset(other, BEGIN, DAYKEY, [SITE], meta, "verification")[SITE]
    if a != b or T not in a:
        raise ValueError("Different event histories")
    if any((s - START) % STEP for s in a):
        raise ValueError("Gauge is off grid")
    return a


def clock(raw, delay=None):
    return {
        t: max(v[2], t) if delay is None else t + delay * 60 for t, v in raw.items()
    }


def sealed(ready, cutoff, exclude=None):
    return sorted(
        t for t, c in ready.items() if t <= cutoff and c <= cutoff and t != exclude
    )


def first_slot(start, step):
    return ((start + step - 1) // step) * step


def opportunity(ready, event, limit):
    start = ready[event]
    if start > limit:
        raise ValueError("No eligible event in window")
    newer = [(arrival, t) for t, arrival in ready.items() if t > event]
    first = min(newer, default=(None, None))
    stop = min(start + 24 * HOUR, limit + 1)
    if first[0] is not None:
        stop = min(stop, first[0])
    stop = max(start, stop)
    report = {
        "receipt": epoch(start),
        "exposure_s": stop - start,
        "censored": first[0] is None or first[0] > stop,
        "superseded_at": epoch(first[0])
        if first[0] is not None and first[0] <= limit
        else None,
        "superseding_measurement": epoch(first[1])
        if first[0] is not None and first[0] <= limit
        else None,
        "same_batch": sum(v == start for v in ready.values()),
        "same_batch_later": sum(v == start and t > event for t, v in ready.items()),
    }
    for k, step in (("quarter", STEP), ("hour", HOUR)):
        stamps = list(range(first_slot(start, step), stop, step))
        if not all(sealed(ready, c)[-1] == event for c in stamps):
            raise ArithmeticError("Exposure timing")
        report[k] = {
            "intervals": len(stamps),
            "first": epoch(stamps[0]) if stamps else None,
        }
    return report


def reference(raw, ready, cutoff, exclude=None):
    history = sealed(ready, cutoff, exclude)
    if not history:
        return None
    end = START + ((cutoff - START) // STEP) * STEP
    index = (end - START) // STEP
    prefix = np.full(index + 1, np.nan)
    for s in history:
        prefix[(s - START) // STEP] = raw[s][0]
    # The hold begins at the moving cutoff, not the earlier reference start.
    from actual_hold import Sealed
    from fdmr_runner import delta

    db = Sealed(START, SITE, prefix)
    rates, how = delta.carried_on(
        db, sources()[SITE], START, (END - START) // STEP + 1, end, False
    )
    latest = history[-1]
    if "held" not in how or not np.allclose(
        rates[index:], raw[latest][0], rtol=1.0e-11, atol=1.0e-10
    ):
        raise ArithmeticError(
            "Operating hold does not agree with the currently eligible report"
        )
    return latest, float(rates[-1])


def targets(raw, cutoff, held):
    out = {}
    for label, stop in (
        ("hour", cutoff + HOUR),
        ("day", cutoff + 24 * HOUR),
        ("remaining", END),
    ):
        y = np.array([v[0] for t, v in raw.items() if cutoff < t <= min(stop, END)])
        if len(y):
            error = held - y
            out[label] = {
                "n": len(y),
                "rmse": np.sqrt(error @ error / len(error)),
                "mae": np.mean(abs(error)),
                "bias": np.mean(error),
            }
        else:
            out[label] = {"n": 0}
    return out


def inspect(raw, delay=None):
    ready = clock(raw, delay)
    exposure = opportunity(ready, T, END)
    initial = ready[T]
    earlier = [c for c in ready.values() if initial < c <= END]
    cutoff = {"initial": initial, "next_quarter": first_slot(initial, STEP)}
    if earlier:
        cutoff["next_batch"] = min(earlier)
    report = {}
    for key, when in cutoff.items():
        if when > END:
            continue
        eligible = sealed(ready, when)
        info = {
            "cutoff": epoch(when),
            "visible": len(eligible),
            "earlier_two_hours": sum(T - 2 * HOUR <= t < T for t in eligible),
            "earlier_day": sum(T - 24 * HOUR <= t < T for t in eligible),
        }
        for method, deny in (("raw", None), ("exclude_event", T)):
            available = reference(raw, ready, when, deny)
            if available is None:
                info[method] = None
            else:
                at, value = available
                info[method] = {
                    "latest": epoch(at),
                    "age_s": when - at,
                    "event_latest": at == T,
                    "prior_in_two_hours": bool(T - 2 * HOUR <= at < T),
                    "metrics": targets(raw, when, value),
                }
        report[key] = info
    return {"exposure": exposure, "cutoffs": report}


def evaluate(op, ref):
    raw = event_rows(op, ref)
    stamps = {
        epoch(t): {"receipt": epoch(v[2]), "qualifier": v[1]}
        for t, v in raw.items()
        if T - 2 * HOUR <= t <= T + 2 * HOUR
    }
    return {
        "event": epoch(T),
        "local_stamps": stamps,
        "recorded": inspect(raw),
        "ideal_minutes": {str(m): inspect(raw, m) for m in DELAYS},
    }


if __name__ == "__main__":
    d = evaluate(*sys.argv[1:3])
    save(d, sys.argv[3])
    print(d["recorded"]["exposure"])
    for k, r in d["recorded"]["cutoffs"].items():
        print(
            k,
            r["cutoff"],
            r["earlier_two_hours"],
            r["earlier_day"],
            [
                (a, r[a]["latest"], round(float(r[a]["metrics"]["day"]["rmse"]), 4))
                if r[a] is not None
                else (a, None)
                for a in ("raw", "exclude_event")
            ],
        )
    for k, r in d["ideal_minutes"].items():
        e = r["exposure"]
        print(
            k,
            e["exposure_s"],
            e["quarter"]["intervals"],
            e["hour"]["intervals"],
            r["cutoffs"]["initial"]["exclude_event"]["prior_in_two_hours"],
        )
