"""Supplement the preregistered omission checks with every forecast interval."""

import sys
from itertools import combinations
from pathlib import Path

import dropout
from inputs import KEYS, SITES, database, load, save
from judge import BANDS


def run(root, archive):
    original = load(root / "outages.json")
    old = tuple(original["fields"])
    assert old == dropout.BANDS
    points = load(root / "dropout.json")["rows"]
    masks = {z: [] for n in range(4) for z in combinations(range(6), n)}
    db = database(archive)
    try:
        for d in KEYS:
            dropout.site_results(root, db, d, masks, points)
    finally:
        db.close()
    extra = {k: {} for k in ("retained", "all_sites")}
    full = tuple(s for s in BANDS if s not in old)
    for m, rows in masks.items():
        label = " ".join(SITES[i] for i in m) if m else "none"
        removed = {SITES[i] for i in m}
        for mode, records in extra.items():
            if mode == "all_sites" and len(m) != 1:
                continue
            kept = (
                rows
                if mode == "all_sites"
                else [v for v in rows if v["site"] not in removed]
            )
            report = dropout.summarize(kept)
            assert report == original[mode][label]
            avg, _, _ = dropout.pool(kept)
            records[label] = {k: [avg[k][j] for j in full] for k in report["values"]}
    save(root / "outage-bands.json", {"fields": full, **extra})
    for count in range(3):
        scores = [
            s
            for z, s in extra["retained"].items()
            if (0 if z == "none" else len(z.split())) == count
        ]
        for j, band in enumerate(full):
            gains = [s["pair"][j] - s["plain"][j] for s in scores]
            print(count, band, len(scores), min(gains), max(gains))


if __name__ == "__main__":
    run(*map(Path, sys.argv[1:]))
