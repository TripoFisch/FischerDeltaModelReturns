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

from trials import ARMS, settings

ROOT = Path(__file__).resolve().parent
SOUTH = ("OBI", "MDM", "OH4", "VCU")
MARSH = ("FFFC1", "RYEC1")
DAYS = {11, 12, 13, 14, 20, 21, 22, 23, 24, 25}
MODELS = ("dsm2", "current", *ARMS, "last")
BANDS = ((6, 24), (24, 48), (48, 120), (6, 120))


def read_pairs(root=ROOT):
    data = gzip.decompress((root / "matched.csv.gz").read_bytes())
    audit = json.loads((root / "inventory.json").read_bytes())
    assert hashlib.sha256(data).hexdigest() == audit["matched_csv_sha256"]
    previous = json.loads((root.parent / "twentyseventh" / "inventory.json").read_bytes())
    assert audit["previous"] == previous["matched_csv_sha256"]
    assert audit["cutoff"] == previous["cutoff"]
    for key in ("first02", "first20", "late02", "late20", "gap", "evening"):
        assert key in audit
        case = audit[key]
        assert case["water_sha256"] == previous[key]["water_sha256"]
        for option in MODELS[2:-1]:
            expected = {d for d in DAYS if (d < 15) == key.endswith("02")}
            if key in ("gap", "evening"):
                expected = set(range(15, 20))
            assert set(case[option]) == {str(d) for d in expected}
            for day, run in case[option].items():
                assert run["before"] == previous[key]["marsh"][day]["before"]
                original = run["gauges"][:3]
                assert [g["site"] for g in original] == ["OH4", "VCU", "381142122015801"]
                assert original[2]["mix_length"] == previous[key]["marsh"][day]["gauges"][2]["mix_length"]
                assert all("difference" in g for g in original) and original[2]["return_volume_m3"] > 0
                extra = settings()[option]
                assert [(g["site"], g["channel"]) for g in run["gauges"][3:]] == [
                    (g["site"], g["channel"]) for g in extra]
                for g in run["gauges"]:
                    assert g["site"] not in {"MDM", *MARSH}
                    assert ("difference" in g) != ("skipped" in g)
                    if "difference" in g:
                        assert 18 <= g["hours"] <= 25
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
        assert all(0 < vals[k] < math.inf for k in MODELS if k != "last")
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


def bias(pairs, key):
    return statistics.fmean(v[key] - v["observed"] for _, v in pairs)


def regional(rows, sites, key, reference="dsm2"):
    per = [scores(pick(rows, [site], BANDS[-1])) for site in sorted(sites)]
    ratios = [sc[key]/sc[reference] for sc in per]
    return (sum(r < 1 for r in ratios), statistics.median(ratios))


def failures(rows, option):
    """Retain every station in both the collateral test and head-to-head count."""
    points = {x[1] for x in rows}
    target = {g["site"] for g in settings()[option]}
    for start in ("first", "late", "gap", "evening"):
        sample = [r for r in rows if r[0] == start]
        assert {r[2] for r in sample} == (DAYS if start in ("first", "late") else set(range(15, 20)))
        before = regional(sample, points, "current")
        after = regional(sample, points, option)
        if start == "first" and (after[0] < before[0] or round(after[1], 5) > round(before[1], 5)):
            yield start, "Delta-wide wins or median", before, after
        if target and regional(sample, target, option, "current")[1] >= 1:
            yield start, "no median improvement in the target area"
        for band in BANDS:
            for site in sorted(points):
                s = scores(pick(sample, [site], band))
                if s[option] > 1.05*s["current"]:
                    yield start, band, site, "collateral loss", s[option]/s["current"] - 1
        if option in ("edge", "shoal"):
            bay = scores(pick(sample, ["GZL"], BANDS[-1]))
            if option == "edge" and start == "first" and (bay[option] >= bay["dsm2"] or after[0] <= 28):
                yield start, "no additional Grizzly Bay win"
            if bay[option] >= bay["current"]:
                yield start, "Grizzly Bay"
        if option == "west":
            continue
        for actual in (False, True):
            clock = "published" if actual else "issue"
            for sites in (MARSH, MARSH[:1], MARSH[1:]):
                pairs = pick(sample, sites, BANDS[2], actual)
                sc = scores(pairs)
                if sc[option] >= sc["dsm2"]:
                    yield start, clock, sites, "DSM2 closer"
                if sites == MARSH and sc[option] >= sc["current"]:
                    yield start, clock, "Mallards pooled"
                if sites == MARSH[:1] and start == "first" and not actual:
                    if sc[option] > .95*sc["current"] or abs(bias(pairs, option)) >= abs(bias(pairs, "current")):
                        yield start, "First Mallard error or bias"
            if scores(pick(sample, SOUTH, BANDS[0], actual))[option] >= scores(pick(sample, SOUTH, BANDS[0], actual))["dsm2"]:
                yield start, clock, "South Delta"


def promotion(rows):
    assert len({x[1] for x in rows}) == 31 and len(rows) == 77942
    primary = [r for r in rows if r[0] == "first"]
    points = {r[1] for r in primary}
    passed = []
    print("Primary wins, median station error ratio and decision")
    for name in ARMS:
        reasons = list(failures(rows, name))
        print(name, regional(primary, points, name), reasons or "passed")
        if not reasons:
            passed.append(name)
    def rank(name):
        wins, ratio = regional(primary, points, name)
        return (-wins, ratio)
    return min(passed, key=rank) if passed else "current"


def pulse(primary):
    data = gzip.decompress((ROOT / "pulse-matched.csv.gz").read_bytes())
    audit = json.loads((ROOT / "pulse-inventory.json").read_bytes())
    assert hashlib.sha256(data).hexdigest() == audit["matched_csv_sha256"]
    reference = json.loads((ROOT / "inventory.json").read_bytes())
    assert audit["previous"] == reference["previous"]
    for group in ("first02", "first20"):
        assert audit[group]["water_sha256"] == reference[group]["water_sha256"]
        for day, a in audit[group]["pulse"].items():
            b = a["solver"]
            assert a["before"] == reference[group]["marsh"][day]["before"]
            assert math.isclose(b["mass_start"], a["before"]+a["added"], rel_tol=1e-10)
            assert abs(b["unaccounted"]-b["junction_flux"]) < 1e-8*a["before"]
    extra = csv.DictReader(data.decode().splitlines())
    for base, other in zip(primary, extra, strict=True):
        assert base[:3] == ("first", other["station"], datetime.fromtimestamp(int(other["issue"]), timezone.utc).day)
        assert base[3] == int(other["lead"]) and base[-1]["observed"] == float(other["observed"])
        base[-1]["pulse"] = float(other["pulse"])
    for band in BANDS:
        test = pick(primary, ["MDM"], band)
        for k in ("current", "pulse", "dsm2"):
            err = math.sqrt(statistics.mean((v[k]-v["observed"])**2 for _, v in test))
            print("MDM", band, k, round(err, 4))
        if band == BANDS[0]:
            span, centred = swings(test)
            print("Swing and centred error", span["observed"], span["current"], span["pulse"], centred["pulse"])
            for fn in (min, max):
                delta = []
                for day in sorted(DAYS):
                    vs = [v for d, v in test if d == day]
                    delta.append(abs(fn(v["pulse"] for v in vs)-fn(v["observed"] for v in vs)))
                print("Absolute miss", fn.__name__, statistics.mean(delta))


if __name__ == "__main__":
    rows = list(read_pairs())
    winner = promotion(rows)
    print("Choice", winner)
    pulse([r for r in rows if r[0] == "first"])
    for label in ("first", "late", "gap", "evening"):
        group = [r for r in rows if r[0] == label]
        points = {r[1] for r in group}
        print(label, len(group), *[regional(group, points, name) for name in ("current", winner)])
        for site in sorted(points):
            values = scores(pick(group, [site], BANDS[-1]))
            print(site, *(round(values.get(n, math.nan), 4) for n in ("dsm2", "current", winner, "last")))
