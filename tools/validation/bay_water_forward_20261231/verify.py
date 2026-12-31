"""Read-only exact-clock verification of the two water forecast locks."""
from contextlib import closing
import json
import math
from pathlib import Path
import sqlite3
import sys
import time

sys.path.insert(0, str(Path(__file__).resolve().parent))
import seal  # noqa: E402

DIGEST = {"primary": "6595d02f22087360dc72a0ee6f4344f34ef774170f362d69551b3be2b8daf782",
          "supplement": "65cc6468c25f2f9bde910d31b6a0871081b6065a7d4485a521fee88dac982d61"}


def load(folder, key):
    receipt = json.loads((folder / "receipt.json").read_bytes())
    raw = (folder / "forecasts.json").read_bytes()
    if not (DIGEST[key] == receipt["sha256"] == seal.sha(raw) and
            seal.PUB < receipt["sealed"] < seal.START and receipt["cycle"] == seal.CYCLE
            and receipt["published"] == seal.PUB and receipt["start"] == seal.START):
        raise ValueError("Receipt or forecast mismatch")
    data = json.loads(raw)
    if sorted(data) != sorted(receipt["series"]):
        raise ValueError("Station inventory mismatch")
    return data


def stats(targets, obs, asof, methods, bounds):
    valid = [r for r in targets if r["t"] in obs and r["t"] <= asof]
    d = dict(expected=len(targets), elapsed=sum(r["t"] <= asof for r in targets), observed=len(valid))
    if valid:
        actual = [obs[r["t"]] for r in valid]
        d["rmse"] = {m: math.sqrt(sum((r[m]-v)**2 for r, v in zip(valid, actual))/len(valid)) for m in methods}
        if bounds:
            def within(z):
                return bounds[0] <= z <= bounds[1]
            d["misses"] = {m: sum(within(v) and not within(r[m]) for r, v in zip(valid, actual)) for m in methods}
            d["extra"] = {m: sum(not within(v) and within(r[m]) for r, v in zip(valid, actual)) for m in methods}
    return d


def report(field, obs, asof, extra):
    track = field["forecasts"]
    clocks = [r["t"] for r in track]
    if not (clocks == sorted(set(clocks)) and clocks[0] >= seal.START and clocks[-1] <= seal.PUB+14*seal.DAY):
        raise ValueError("Target clock mismatch")
    methods = sorted(set(track[0])-{"t"})
    if extra:
        methods = [m for m in methods if m in ("issued", "hold", "strictSupplement")]
    if not all(all(math.isfinite(r[m]) for m in methods) for r in track):
        raise ValueError("Invalid series")
    limits = [11.9, 21.9] if field["site"] == "SCQC1" and field["quantity"] == "water_temperature" else None

    def window(start, end):
        return stats([r for r in track if start <= seal.score.lead(r["t"], seal.PUB) <= end],
                     obs, asof, methods, limits)

    days = {day: window(day, day) for day in range(1, 15)}
    later = window(3, 14)
    qualifies = (asof >= seal.STOP + seal.DAY and all(days[day]["observed"] for day in range(3, 15))
                 and later["observed"] >= 0.80 * later["expected"] and "hold" in methods)
    return dict(firstTwo=window(1, 2), later=later, days=days, coverageEligible=bool(qualifies))


def run(root, monitor, asof):
    if asof < seal.START or asof > int(time.time()):
        raise ValueError("Outside the independent observation window")
    result = dict(asOf=asof, pending=asof < seal.STOP + seal.DAY)
    with closing(sqlite3.connect(monitor.resolve().as_uri()+"?mode=ro", uri=True)) as db:
        db.execute("BEGIN")
        for name, path in [("primary", "forward-0600"), ("supplement", "supplement-0600")]:
            result[name] = {}
            for key, v in load(root / path, name).items():
                query = ("SELECT t,value,unit FROM obs JOIN series ON series_id=id "
                         "WHERE source=? AND site=? AND parameter=? AND t BETWEEN ? AND ? "
                         "AND fetched_at BETWEEN t AND ? AND value IS NOT NULL")
                obs = {}
                for t, x, unit in db.execute(query, (v["source"], v["site"], v["quantity"], seal.START,
                                                     min(asof, seal.STOP), asof)):
                    if unit != seal.score.BANDS[v["quantity"]][1] or t in obs or not math.isfinite(x):
                        raise ValueError("Observation units, clock or finite check failed")
                    obs[t] = x
                result[name][key] = report(v, obs, asof, name == "supplement")
    return result


if __name__ == "__main__":
    root, db, output = map(Path, sys.argv[1:4])
    result = run(root, db, int(sys.argv[4]))
    with output.open("xb") as f:
        f.write(seal.encoded(result))
    print("Pending", result["pending"], "series", len(result["primary"]))
