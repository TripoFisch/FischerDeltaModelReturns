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
KEYS = "start station channel issue published lead reading observed dsm2 banks last verified".split()
TARGETS = "OH4 OBI".split()


def sha(data):
    return hashlib.sha256(data).hexdigest()


def read():
    previous = ROOT.parent / "thirtieth"
    frozen = gzip.decompress((previous / "matched.csv.gz").read_bytes())
    original = csv.DictReader(frozen.decode().splitlines())
    prior = json.loads((previous / "inventory.json").read_bytes())
    audit = json.loads((ROOT / "inventory.json").read_bytes())
    raw = gzip.decompress((ROOT / "matched.csv.gz").read_bytes())
    assert sha(raw) == audit["matched_csv_sha256"]
    assert sha(frozen) == prior["matched_csv_sha256"] == audit["previous_sha256"]
    setting, *others = audit["settings"]
    assert others == prior["settings"][1:]
    old = prior["settings"][0]
    assert setting == dict(
        old, length_m=20000,
        channels=old["channels"] + list(range(236, 245)) + [232, 255, 257, 252, 253, 254],
    )
    runs = []
    for label in ("first02", "first20", "late02", "late20", "gap", "evening", "recent"):
        assert prior[label]["water_sha256"] == audit[label]["water_sha256"]
        trials = audit[label]["promoted"]
        assert set(trials) == set(prior[label]["verified"])
        for day, result in trials.items():
            assert result["before"] == prior[label]["verified"][day]["before"]
            runs.append(result)
    assert len(runs) == 34
    for run in runs:
        check, before = run["solver"], run["before"]
        assert abs(check["unexplained"]) < 1e-8 * before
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
        original, csv.DictReader(raw.decode().splitlines()), strict=True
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
        for model in ("observed", "verified", "dsm2", "loop", "common", "reach", "promoted"):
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
            ratio = rms(pairs, "promoted") / rms(pairs, "verified")
            maximum = max(maximum, ratio - 1)
            assert ratio <= 1.05, (group, clock, s, lo, hi, ratio)
            if (lo, hi) == BANDS[-1]:
                full[s] = {
                    k: rms(pairs, k)
                    for k in ("verified", "promoted", "last", "dsm2")
                }
    assert len(full) == 31
    if clock == "lead":
        for site in TARGETS:
            assert full[site]["promoted"] < full[site]["verified"]

    def score(key):
        def count(other):
            return sum(v[key] < v[other] for v in full.values() if v[other] is not None)

        return (
            count("dsm2"),
            count("last"),
            median(v[key] / v["dsm2"] for v in full.values()),
            median(v[key] / v["last"] for v in full.values() if v["last"] is not None),
        )

    old, new = score("verified"), score("promoted")
    print(clock, group, old, "->", new, "largest increase", f"{maximum:.2%}")
    if group == "first" and clock == "lead":
        assert new[:2] == old[:2] == (30, 7)
        assert new[2] <= old[2] and new[3] <= old[3]
        assert sum(v["last"] is not None for v in full.values()) == 24
        assert sum(v["promoted"] < 0.95 * v["dsm2"] for v in full.values()) == 18
        for site in [*TARGETS, "HOL", "MDM"]:
            print(site, full[site])


if __name__ == "__main__":
    for label, observations in read().items():
        for axis in ("lead", "elapsed"):
            compare(label, observations, axis)
