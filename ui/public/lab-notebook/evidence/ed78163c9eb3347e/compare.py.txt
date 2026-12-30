"""Read-only synthetic OpenET poll replay. Dates are offsets from 30 December."""
import json
from datetime import date, timedelta
from statistics import mean

DAY0 = date(2026, 12, 30)
PLANS = ("rotation", "ladder", "bracket")


def choose(plan, prev):
    lag, result, low, high, count = prev
    if result not in {"404", "empty", "ok"}:
        return 0, -1, None, 0
    if plan != "bracket":
        limit = 14 if plan == "rotation" else 35
        return (lag + 7 if lag < limit and result != "ok" else 0), -1, None, 0
    # Only the age of the last cutoff and its response enter the search.
    # A recent probe every fourth successful poll lets us find recoveries.
    if result == "ok":
        high = lag
        if lag == 0 or count >= 3:
            return 0, -1, None, 0
        return (low + high + 1) // 2, low, high, count + 1
    low = lag
    if high is not None and low < high:
        return (low + high + 1) // 2, low, high, 0
    if lag >= 35:
        return 0, -1, None, 0
    return lag + 7, low, None, 0


def week(boxes, now):
    common = set.intersection(*boxes)
    for last in range(now - 1, now - 46, -1):
        if all(d in common for d in range(last - 6, last + 1)):
            return last
    return None


def lag_at(case, day, i):
    if isinstance(case, int):
        return case
    if case == "mixed":
        return [3, 10, 5, 6, 8, 12][i]
    if case == "recovery":
        return 18 if day < 12 else 0
    if case == "fluctuation":
        return [6, 5, 8, 9, 10, 8, 6, 5, 3, 1, 4, 5, 11, 12, 13, 1][day // 2]
    if case == "independent":
        return [15, 16, 11, 6, 4, 3, 4, 7, 8, 10, 12, 14, 7, 4, 5, 3][day // 2]
    return 13


def replay(case, plan, offset):
    # Dec 17 for box 1 and Dec 16 for boxes 2-6. All have the same first date.
    initial = [set(range(-94, -12 if i == 0 else -13)) for i in range(6)]
    if case == "holes":
        initial[2].remove(-17)
        initial[4].remove(-20)
    held = [s.copy() for s in initial]
    available = [s.copy() for s in initial]
    histories = [(0, "start", -1, None, 0)] * 6
    calls = refusals = absent = 0
    first = None
    losses, ends = [], []
    for d in range(31):
        now = offset + d
        for i in range(6):
            end = now - 1 - lag_at(case, d, i)
            available[i].update(range(-94, end + 1))
            if d % 2:
                continue
            lag, low, high, successes = choose(plan, histories[i])
            cut = now - 1 - lag
            missing = next((t for t in range(now - 60, cut + 1) if t not in held[i]), cut + 1)
            begin = max(now - 60, missing - 7)
            assert begin <= cut < now
            calls += 1
            if case == "alternating" and (d // 2) % 2:
                response = "429"
            elif case in ("offline", "429", "outage"):
                response = "404" if case == "outage" else case
            elif cut > end and case != "partial":
                response = "empty" if case == "empty" else "404"
            else:
                response = "ok" if begin <= end else "empty"
            if response == "ok":
                held[i].update(range(begin, min(end, cut) + 1))
            else:
                refusals += 1
            histories[i] = lag, response, low, high, successes
        ideal, got = week(available, now), week(held, now)
        assert all(a <= b for a, b in zip(initial, held))
        if got is None:
            absent += 1
        else:
            assert ideal is not None and got <= ideal
            losses.append(ideal - got)
            if got > -14 and first is None:
                first = d
        ends.append(got)
    assert calls == 96
    return {"case": str(case), "offset": offset, "plan": plan, "calls": calls, "refused": refusals,
            "missing": absent, "first_day": first, "mean_days_behind": round(mean(losses), 3) if losses else None,
            "worst_days_behind": max(losses, default=None),
            "end": (DAY0 + timedelta(days=ends[-1])).isoformat() if ends[-1] is not None else None,
            "last_day_offsets": ends}


if __name__ == "__main__":
    cases = [*range(36), "mixed", "holes", "recovery", "partial", "empty", "offline", "429", "outage",
             "fluctuation", "independent"]
    print(json.dumps([replay(c, p, offset) for offset in (0, 4) for c in cases for p in PLANS],
                     separators=(",", ":")))
