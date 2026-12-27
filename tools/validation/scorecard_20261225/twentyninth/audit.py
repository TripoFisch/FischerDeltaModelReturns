"""Audit the published control, three candidate forecasts and their common observations."""
import csv
import gzip
import hashlib
import json
import math
from collections import defaultdict
from pathlib import Path
from statistics import median

ROOT = Path(__file__).resolve().parent
CANDIDATES = ("tide", "trend", "short")
FIELDS = ("dsm2", "live", *CANDIDATES, "last")
WINDOWS = ((6, 24), (24, 48), (48, 120), (6, 120))
TARGETS = ("GZL", "MRZ", "PCT")


def read():
    buf = (ROOT / "paired.csv.gz").read_bytes()
    assert hashlib.sha256(buf).hexdigest() == "0a2564f7584f976659cea8748196fc693396d7160591945a2094b8aab96e7eb4"
    budgets = json.loads((ROOT / "budgets.json").read_bytes())
    assert len(budgets) == 3 * 24
    for before, increment, start, residual in budgets.values():
        assert abs(start - increment - before) < 1e-9 * before
        assert abs(residual) < 1e-8 * start
    print("Largest unexplained fraction", max(abs(r) / start for _, _, start, r in budgets.values()))
    raw = gzip.decompress((ROOT.parent / "twentyeighth/matched.csv.gz").read_bytes())
    original = iter(r for r in csv.DictReader(raw.decode().splitlines()) if r["start"] in ("first", "late"))
    rows = defaultdict(list)
    seen = set()
    for row in csv.DictReader(gzip.decompress(buf).decode().splitlines()):
        group, site = row["group"], row["site"]
        issue, lead, pub, at = (int(row[k]) for k in ("issue", "lead", "published", "reading"))
        key = site, issue, lead
        assert key not in seen
        seen.add(key)
        target = issue + lead * 3600
        assert 6 <= lead < 120 and pub < min(at, target) and abs(at - target) <= 1800
        if group == "later":
            assert 1798324200 < min(at, target) and target <= 1798344000 and lead < 24
        else:
            r = next(original)
            assert r["station"] == site and r["start"] == group and r["banks"] == row["live"]
            for col in ("issue", "lead", "published", "reading", "observed", "channel", "dsm2", "last"):
                assert r[col] == row[col]
        v = {k: float(row[k]) for k in (*FIELDS, "observed") if row[k]}
        assert all(0 < v[k] < math.inf for k in ("observed", *FIELDS[:-1]))
        rows[group, site].append((lead, at, v))
    assert next(original, None) is None and len(rows) == 93
    return rows


def scores(rows, group, lo, hi):
    for (g, site), values in sorted(rows.items()):
        if g != group:
            continue
        sample = [v for h, at, v in values if lo <= h < hi]
        if not sample:
            continue
        out = {"pairs": len(sample)}
        for k in FIELDS:
            if all(k in v for v in sample):
                out[k] = math.sqrt(sum((v[k] - v["observed"])**2 for v in sample) / len(sample))
        yield site, out


def audit(rows, writer=None):
    for group in ("first", "late", "later"):
        print(group, "pairs", sum(len(v) for (g, _), v in rows.items() if g == group),
              "distinct readings", len({(s, t) for (g, s), v in rows.items() if g == group for _, t, _ in v}))
        losses = defaultdict(list)
        for low, high in WINDOWS[:1] if group == "later" else WINDOWS:
            all_sites = dict(scores(rows, group, low, high))
            for s, result in all_sites.items():
                if writer:
                    writer.writerow([group, s, "PSU" if s in ("FFFC1", "RYEC1") else "uS/cm", low, high-1,
                                     result["pairs"], *[result.get(k, "") for k in FIELDS]])
                for option in CANDIDATES:
                    losses[option].append((result[option]/result["live"]-1, s, low, high-1))
        assert len(all_sites) == 31
        for option in ("live", *CANDIDATES):
            ratios = [r[option] / r["dsm2"] for r in all_sites.values()]
            wins = sum(v < 1 for v in ratios)
            clear = sum(v < .95 for v in ratios)
            hold = [r[option] < r["last"] for r in all_sites.values() if "last" in r]
            print(option, "wins", wins, "clear", clear, "median", round(median(ratios), 5),
                  "beat last", sum(hold), "/", len(hold))
            if option in CANDIDATES:
                harm, code, lo, hi = max(losses[option])
                print("  largest increase", code, lo, hi, f"{harm:.2%}", "FAIL" if harm > .05 else "within 5%")
        for s in (*TARGETS, "HUN"):
            print(s, *(round(all_sites[s][k], 2) for k in FIELDS[:-1]))


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--csv", type=Path, help="write all station scores to a new file")
    args = parser.parse_args()
    data = read()
    if args.csv:
        with args.csv.open("x", encoding="utf-8", newline="") as f:
            out = csv.writer(f, lineterminator="\n")
            out.writerow(["group", "site", "unit", "from_hour", "through_hour", "pairs", *FIELDS])
            audit(data, out)
    else:
        audit(data)
