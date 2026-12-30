"""Audit deep probes against every permitted transition in the plan."""
import csv
import importlib.util
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("fixture", HERE.parent / "openet_delivery_20261230" / "compare.py")
test = importlib.util.module_from_spec(spec)
spec.loader.exec_module(test)
ordinary, old_lag = test.choose, test.lag_at


def lag_at(case, day, i):
    if isinstance(case, tuple):
        start, until, restored = case
        return start if day < until else restored
    if case == "asymmetric":
        return 21 if i == 0 else 0
    if case == "alternating":
        return 21
    return old_lag(case, day, i)


def choose(plan, prev):
    if plan == "rotation":
        return ordinary(plan, prev)
    lag, result, phase, older, turn = prev
    if result not in {"404", "empty", "ok"} or (result == "ok" and lag <= 14):
        return 0, -1, None, 0
    if phase < 0:
        if lag < 14:
            return lag + 7, -1, None, 0
        return 0, 0, 28, 0
    if plan == "alternate":
        pair = (21, 28) if turn % 2 == 0 else (7, 14)
        return (*pair, 0)[phase], (phase + 1) % 3, older, turn + int(phase == 2)
    if lag > 14 and result == "ok":
        older = min(older, lag - 7)
    if phase == 2:
        return 0, 0, older, turn + 1
    first = older
    return first + 7 * phase, phase + 1, older, turn


test.lag_at = lag_at
test.choose = choose


def compare(case, offset):
    base, *trials = [test.replay(case, p, offset) for p in ("rotation", "alternate", "toward")]
    for trial in trials:
        pairs = list(zip(base["last_day_offsets"], trial["last_day_offsets"]))
        penalties = [a - b for a, b in pairs if a is not None and b is not None]
        restored = case[1] if isinstance(case, tuple) else 0
        def wait(run):
            if not isinstance(case, tuple):
                return None
            for d, actual in enumerate(run["last_day_offsets"]):
                if d >= restored and actual is not None and actual >= offset + restored - 1 - case[2]:
                    return d - restored
            return 31 - restored
        yield (str(case), offset, trial["plan"], trial["calls"], base["refused"], trial["refused"],
               base["missing"], trial["missing"], base["mean_days_behind"], trial["mean_days_behind"],
               max(penalties), sum(p > 0 for p in penalties), wait(base), wait(trial))


if __name__ == "__main__":
    out = csv.writer(sys.stdout, lineterminator="\n")
    out.writerow("case offset plan calls refusals0 refusals missing0 missing mean0 mean max_loss days_worse wait0 wait".split())
    cases = [*range(36), "mixed", "holes", "recovery", "partial", "empty", "offline", "429", "outage",
             "fluctuation", "independent", "asymmetric", "alternating"]
    cases += [(a, d, b) for a in (15, 21, 32) for d in range(6, 29, 2) for b in (0, 4, 10)]
    for offset in (0, 4):
        for c in cases:
            out.writerows(compare(c, offset))
