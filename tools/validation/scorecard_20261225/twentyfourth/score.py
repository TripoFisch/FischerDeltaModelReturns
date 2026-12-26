"""Reproduce all scores and the frozen promotion checks using only the standard library."""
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
MODELS = ("dsm2", "sturgeon", "marsh", "south", "both", "last")
DAYS = {11, 12, 13, 14, 20, 21, 22, 23, 24, 25}


def read_pairs():
    data = gzip.decompress((ROOT / "matched.csv.gz").read_bytes())
    audit = json.loads((ROOT / "inventory.json").read_bytes())
    assert hashlib.sha256(data).hexdigest() == audit["matched_csv_sha256"]
    for tag in ("02", "20"):
        case = audit[tag]
        budgets = [case["original"]]
        for option in ("south", "marsh", "both"):
            for run in case[option].values():
                c = run["solver"]
                assert math.isclose(c["mass_start"], run["before"] + run["added"], rel_tol=1e-10)
                assert math.isclose(run["added"], sum(g.get("added", 0) for g in run["gauges"]),
                                    abs_tol=1e-11 * run["before"])
                budgets.append(c)
        for c in budgets:
            assert abs(c["unaccounted"] - c["junction_flux"]) < 1e-8 * c["mass_start"]
    seen = set()
    for r in csv.DictReader(data.decode().splitlines()):
        site = r["station"]
        t, pub, hour, measured = (int(r[k]) for k in ("issue_utc_s", "published_by_utc_s", "lead_h", "reading_utc_s"))
        target = t + 3600 * hour
        day = datetime.fromtimestamp(t, timezone.utc).day
        assert day in DAYS and 6 <= hour < 120
        assert min(measured, target) > pub and abs(target - measured) <= 1800
        assert (site, t, hour) not in seen
        seen.add((site, t, hour))
        assert all(0 < float(r[k]) < math.inf for k in MODELS[:-1])
        errors = {k: float(r[k]) - float(r["observed"]) for k in (*MODELS, "issued_dsm2", "issued_sturgeon") if r[k]}
        yield site, day, hour, errors


def score(rows):
    """Pool squared errors before taking the root. Preserve original issue sparsity."""
    pairs = [r for r in rows if "issued_dsm2" in r and "issued_sturgeon" in r]
    def rms(key, group):
        return math.sqrt(statistics.fmean(r[key] ** 2 for r in group))

    out = {"n": len(rows), **{k: rms(k, rows) for k in MODELS[:-1]}}
    last = [r for r in rows if "last" in r]
    if last:
        out.update(n_last=len(last), last=rms("last", last))
    if pairs:
        out.update(n_issued=len(pairs), **{k: rms(k, pairs) for k in ("issued_dsm2", "issued_sturgeon")})
    return out


def summarize(rows, start=6, stop=24, days=DAYS):
    stations = defaultdict(list)
    for site, day, hour, errors in rows:
        if day in days and start <= hour < stop:
            stations[site].append(errors)

    table = {site: score(records) for site, records in stations.items()}
    for region, sites in (("south", SOUTH), ("marsh", MARSH), ("south_independent", SOUTH[:2])):
        assert all(stations[s] for s in sites)
        table[region] = score([r for site in sites for r in stations[site]])
        table[region]["station_median"] = {
            m: statistics.median(table[s][m] for s in sites) for m in MODELS[:-1]
        }
    return table


def misses(table, region, sites, independent):
    ref = table[region]
    problems = []
    if ref[region] >= min(ref["sturgeon"], ref["dsm2"]):
        problems.append("pooled error")
    if table[independent][region] >= table[independent]["sturgeon"]:
        problems.append("independent gauge error")
    for s, a in table.items():
        if s in ("south", "marsh", "south_independent"):
            continue
        refs = ("sturgeon", "dsm2") if s in sites else ("sturgeon",)
        problems.extend(f"{s} vs {m}" for m in refs if a[region] > 1.05 * a[m])
    return problems


if __name__ == "__main__":
    rows = list(read_pairs())
    main = summarize(rows)
    assert len(main) == 28 and {day for _, day, _, _ in rows} == DAYS
    result = {
        "failures": {"marsh": misses(main, "marsh", MARSH, "RYEC1"),
                     "south": misses(main, "south", SOUTH, "south_independent")},
        "hours_6_23": main,
        "dec11_14": summarize(rows, days={11, 12, 13, 14}),
        "dec20_25": summarize(rows, days=set(range(20, 26))),
        "hours_24_47": summarize(rows, 24, 48),
        "hours_48_119": summarize(rows, 48, 120),
    }
    print(json.dumps(result, indent=2, allow_nan=False))
