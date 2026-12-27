"""Check all paired forecasts, unrounded scores and individual promotion limits."""

from collections import defaultdict
import csv
import gzip
import hashlib
import json
import math
from pathlib import Path
from statistics import median

ROOT = Path(__file__).resolve().parent
BANDS = [(6, 24), (24, 48), (48, 120), (6, 120)]
GROUPS = dict(first=23192, late=19570, gap=17595, evening=17585, recent=506)
KEYS = "start station channel issue published lead reading observed dsm2 banks last".split()
TARGETS = "DLC SRH SDC GSS TRN MSD".split()


def sha(data):
    return hashlib.sha256(data).hexdigest()


def original():
    raw = gzip.decompress((ROOT.parent / "twentyeighth/matched.csv.gz").read_bytes())
    assert (
        sha(raw) == "0e7331eebf6067a06b813ee922dfa9620e91f32a6500174e884123e23d2597fa"
    )
    yield from csv.DictReader(raw.decode().splitlines())
    raw = (ROOT.parent / "twentyninth/paired.csv.gz").read_bytes()
    assert (
        sha(raw) == "0a2564f7584f976659cea8748196fc693396d7160591945a2094b8aab96e7eb4"
    )
    for r in csv.DictReader(gzip.decompress(raw).decode().splitlines()):
        if r["group"] == "later":
            yield dict(r, start="recent", station=r["site"], banks=r["live"])


def read():
    audit = json.loads((ROOT / "inventory.json").read_bytes())
    raw = gzip.decompress((ROOT / "matched.csv.gz").read_bytes())
    assert sha(raw) == audit["matched_csv_sha256"]
    assert (
        sha((ROOT / "grizzly.csv").read_text(encoding="utf-8").encode())
        == audit["grizzly_sha256"]
    )
    runs = [
        run
        for group in audit.values()
        if isinstance(group, dict) and "verified" in group
        for run in group["verified"].values()
    ]
    assert len(runs) == 34
    for run in runs:
        check, before = run["solver"], run["before"]
        assert abs(check["mass_start"] - before - run["added"]) < 1e-9 * before
        assert abs(check["unaccounted"] - check["junction_flux"]) < 1e-8 * before
        assert math.isclose(
            run["added"],
            sum(g.get("added", 0.0) for g in run["gauges"]),
            abs_tol=1e-9 * before,
        )
    print(
        "Largest unexplained share of salt",
        max(abs(r["solver"]["unexplained"]) / r["before"] for r in runs),
    )
    groups = defaultdict(list)
    for old, r in zip(
        original(), csv.DictReader(raw.decode().splitlines()), strict=True
    ):
        assert all(old[k] == r[k] for k in KEYS)
        issue, hour, reading, pub = [
            int(r[k]) for k in ("issue", "lead", "reading", "published")
        ]
        target = issue + 3600 * hour
        assert (
            6 <= hour < 120
            and min(reading, target) > pub
            and abs(reading - target) <= 1800
        )
        assert (r["start"] == "first") == bool(r["miner"])
        for model in ("observed", "banks", "dsm2", "joint", "verified"):
            assert 0 < float(r[model]) < math.inf
        r["elapsed"] = (target - pub) / 3600
        groups[r["start"]].append(r)
    assert {k: len(v) for k, v in groups.items()} == GROUPS
    return groups


def rms(rows, key):
    if all(r[key] for r in rows):
        return math.sqrt(
            sum((float(r[key]) - float(r["observed"])) ** 2 for r in rows) / len(rows)
        )


def compare(group, rows, clock):
    full = {}
    maximum = -math.inf
    for lo, hi in BANDS:
        samples = defaultdict(list)
        for row in rows:
            if lo <= float(row[clock]) < hi:
                samples[row["station"]].append(row)
        for s, pairs in samples.items():
            ratio = rms(pairs, "verified") / rms(pairs, "banks")
            maximum = max(maximum, ratio - 1)
            assert ratio <= 1.05, (group, clock, s, lo, hi, ratio)
            if (lo, hi) == BANDS[-1]:
                full[s] = {
                    k: rms(pairs, k)
                    for k in ("verified", "banks", "last", "dsm2", "joint")
                }
    assert len(full) == 31
    if clock == "lead" and group != "recent":
        assert full["GZL"]["verified"] < full["GZL"]["banks"]
        assert median(full[s]["verified"] / full[s]["banks"] for s in TARGETS) < 1

    def score(key):
        count = lambda other: sum(
            v[key] < v[other] for v in full.values() if v[other] is not None
        )
        return (
            count("dsm2"),
            count("last"),
            median(v[key] / v["dsm2"] for v in full.values()),
        )

    old, new = score("banks"), score("verified")
    print(clock, group, old, "->", new, "largest increase", f"{maximum:.2%}")
    if group == "first" and clock == "lead":
        assert new[0] >= old[0] and new[1] > old[1] and new[2] <= old[2]
        assert full["GZL"]["verified"] < full["GZL"]["dsm2"]
        assert full["MSD"]["verified"] < min(
            full["MSD"][k] for k in ("dsm2", "last", "joint")
        )
        print(
            "Wins beyond 5%",
            sum(v["verified"] < 0.95 * v["dsm2"] for v in full.values()),
        )
        print(
            "Complete last readings", sum(v["last"] is not None for v in full.values())
        )


if __name__ == "__main__":
    for label, observations in read().items():
        for axis in ("lead", "elapsed"):
            compare(label, observations, axis)
