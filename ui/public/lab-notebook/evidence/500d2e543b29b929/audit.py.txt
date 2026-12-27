"""Audit the paired hours, inventory and promotion limits. Uses the standard library."""
import csv
import gzip
import hashlib
import json
import math
import statistics
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SOUTH = ("OBI", "MDM", "OH4", "VCU")
MARSH = ("FFFC1", "RYEC1")
DAYS = {11, 12, 13, 14, 20, 21, 22, 23, 24, 25}
MODELS = ("dsm2", "current", "bank", "marsh", "joint", "south", "mix", "seed", "last")
BANDS = ((6, 24), (24, 48), (48, 120), (6, 120))


def read_pairs(root=ROOT):
    data = gzip.decompress((root / "matched.csv.gz").read_bytes())
    audit = json.loads((root / "inventory.json").read_bytes())
    assert hashlib.sha256(data).hexdigest() == audit["matched_csv_sha256"]
    for key in ("first02", "first20", "late02", "late20", "gap", "evening"):
        assert key in audit
        case = audit[key]
        for option in MODELS[1:-1]:
            if (not key.startswith("first") and option in ("seed", "mix")) or (
                    key in ("gap", "evening") and option == "south"):
                continue
            expected = {d for d in DAYS if (d < 15) == key.endswith("02")}
            if key in ("gap", "evening"):
                expected = set(range(15, 20))
            assert set(case[option]) == {str(d) for d in expected}
            for run in case[option].values():
                assert all("difference" in gauge for gauge in run["gauges"])
                budget = run["solver"]
                assert math.isclose(budget["mass_start"], run["before"] + run["added"], rel_tol=1e-10)
                assert math.isclose(run["added"], sum(g.get("added", 0) for g in run["gauges"]),
                                    abs_tol=1e-11 * run["before"])
                assert abs(budget["unaccounted"] - budget["junction_flux"]) < 1e-8 * budget["mass_start"]
    seen = set()
    for row in csv.DictReader(data.decode().splitlines()):
        site = row["station"]
        issue, pub, hour, reading = (int(row[k]) for k in ("issue", "published", "lead", "reading"))
        target = issue + hour * 3600
        day = datetime.fromtimestamp(issue, timezone.utc).day
        assert 11 <= day <= 25 and 6 <= hour < 120
        assert min(reading, target) > pub and abs(target - reading) <= 1800 and target <= audit["cutoff"]
        assert (site, issue, hour) not in seen
        seen.add((site, issue, hour))
        vals = {k: float(row[k]) for k in ("observed", *MODELS) if row[k]}
        assert all(0 < vals[k] < math.inf for k in MODELS if k not in ("seed", "mix", "last", "south"))
        yield row["start"], site, day, hour, (target-pub)/3600, vals


def pick(rows, sites, band, actual=False, days=range(11, 26)):
    return [(d, v) for _, s, d, h, a, v in rows if s in sites and d in days and band[0] <= (a if actual else h) < band[1]]


def scores(pairs):
    errors = defaultdict(list)
    for _, v in pairs:
        for k in MODELS:
            if k in v:
                errors[k].append((v[k] - v["observed"])**2)
    return {k: math.sqrt(sum(x)/len(x)) for k, x in errors.items() if len(x) == len(pairs)}


def swings(pairs):
    windows = defaultdict(list)
    for day, v in pairs:
        windows[day].append(v)
    ranges, centred = defaultdict(list), defaultdict(list)
    for obs in windows.values():
        if len(obs) < 15:
            continue
        for k in obs[0]:
            if not all(k in v for v in obs):
                continue
            vals = [v[k] for v in obs]
            ranges[k].append(max(vals) - min(vals))
            diff = [v[k] - v["observed"] for v in obs]
            bias = statistics.fmean(diff)
            centred[k].extend((x - bias)**2 for x in diff)
    return ({k: statistics.median(v) for k, v in ranges.items()},
            {k: math.sqrt(statistics.fmean(v)) for k, v in centred.items()})


def print_table(rows, verbose=False):
    points = sorted({x[1] for x in rows})
    print("Stations", len(points), "pairs", len(rows), *MODELS)
    for band in BANDS:
        print("hours", *band)
        for group in [SOUTH, SOUTH[:2], MARSH, *((s,) for s in points)]:
            p = pick(rows, group, band)
            r = scores(p)
            if not r or (not verbose and group[0] not in (*SOUTH, *MARSH, "GZL", "HUN")
                         and max(r["bank"], r["marsh"]) <= r["current"] * 1.05):
                continue
            print("/".join(group), len(p), *(round(r.get(k, math.nan), 3) for k in MODELS))
    for line in swings(pick(rows, ["MDM"], BANDS[0])):
        print({k: round(x, 3) for k, x in line.items()})


def promotion(rows):
    """Check the decisions for each start group without pooling overlapping starts."""
    points = {x[1] for x in rows}
    assert len(points) == 31
    assert len(rows) == 77942
    for start in ("first", "late", "gap", "evening"):
        sample = [r for r in rows if r[0] == start]
        assert {r[2] for r in sample} == (DAYS if start in ("first", "late") else set(range(15, 20)))
        for band in BANDS:
            for site in sorted(points):
                s = scores(pick(sample, [site], band))
                for option in ("bank", "marsh", "joint"):
                    assert s[option] <= 1.05*s["current"], (start, site, band, option, s)
        for option in ("bank", "joint"):
            for actual in (False, True):
                s = scores(pick(sample, SOUTH, BANDS[0], actual))
                assert s[option] < min(s["current"], s["dsm2"])
            independent = scores(pick(sample, SOUTH[:2], BANDS[0]))
            assert independent[option] < min(independent["current"], independent["dsm2"])
            if start == "first":
                for site in SOUTH:
                    s = scores(pick(sample, [site], BANDS[0]))
                    assert s[option] <= 1.05 * min(s["current"], s["dsm2"])
            r, err = swings(pick(sample, ["MDM"], BANDS[0]))
            assert abs(r[option] - r["observed"]) < abs(r["current"] - r["observed"])
            assert err[option] < err["current"]
        for option in ("marsh", "joint"):
            for actual in (False, True):
                s = scores(pick(sample, MARSH, BANDS[2], actual))
                assert s[option] <= 0.90*min(s["current"], s["dsm2"])
            for site in MARSH:
                s = scores(pick(sample, [site], BANDS[2]))
                assert s[option] < min(s["current"], s["dsm2"])
            for band in BANDS[:2]:
                s = scores(pick(sample, MARSH, band))
                assert s[option] <= 1.05*s["current"]
            if start in ("first", "late"):
                for block in (range(11, 15), range(20, 26)):
                    s = scores(pick(sample, MARSH, BANDS[2], days=block))
                    assert s[option] < min(s["current"], s["dsm2"])
        if start in ("first", "late"):
            failed = scores(pick(sample, ["MDM"], BANDS[2]))
            assert failed["south"] > 1.05 * failed["current"]
    print("Passed split, marsh and combined checks. Rejected fringe storage.")


if __name__ == "__main__":
    import sys

    rows = list(read_pairs())
    for label in ("first", "late", "gap", "evening"):
        print(label)
        print_table([r for r in rows if r[0] == label], "--all" in sys.argv)
    promotion(rows)
