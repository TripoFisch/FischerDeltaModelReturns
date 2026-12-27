"""Reconcile the Bay Study encounter indicator with individual measurements."""

import argparse
from collections import Counter
import gzip
import json
from pathlib import Path

from bass_samples import HERE, NAME, PERIODS, REACHES, SHA, read, save, signature


def agreement(samples, expected, empty, all_fish, large_fish):
    selected = samples.intersection(large_fish)
    observed = samples.intersection(expected)
    return dict(
        n=len(samples),
        integrated=len(observed),
        direct=len(selected),
        integrated_only=len(observed - selected),
        direct_only=len(selected - observed),
        measurements_in_empty=len(samples.intersection(empty, all_fish)),
        measured=sum(all_fish[i] for i in samples),
        measured_large=sum(large_fish[i] for i in samples),
        same=selected == observed and not samples.intersection(empty, all_fish),
    )


def reconcile(folder):
    import pyreadr
    import pandas as pd
    import numpy as np

    key = "Baystudy_measured_lengths"
    sub = folder / "lengths"
    (info,) = map(json.loads, (sub / "fetch.jsonl").read_bytes().splitlines())
    assert (
        info["name"] == key + ".rda"
        and info["url"] == f"https://raw.githubusercontent.com/sbashevkin/LTMRdata/{SHA}/data/{key}.rda"
    )
    assert signature((sub / info["name"]).read_bytes()) == info["sha256"]
    path = folder / "Baystudy.csv.gz"
    assert (
        signature(gzip.decompress(path.read_bytes()))
        == read(HERE / "inventory.json")["surveys"]["Baystudy"]["samples_sha256"]
    )
    rows = pd.read_csv(path, dtype=str, keep_default_na=False)
    valid = rows.loc[rows.status.isin(["empty", "detected", "other"]) & rows.reach.isin(REACHES)]
    assert set(valid.date.str[:4].astype(int)) <= set(range(1980, 2026))
    assert len(valid) == valid["sample"].nunique()
    objects = pyreadr.read_r(str(sub / info["name"]))
    assert list(objects) == [key]
    d = objects[key]
    matched = d.loc[d.SampleID.isin(valid["sample"])]
    assert not matched.empty
    bass = matched.loc[matched.Taxa.eq(NAME)]
    count = pd.to_numeric(bass.Count, errors="coerce")
    size = pd.to_numeric(bass.Length, errors="coerce")
    quantity = np.isfinite(count) & (count % 1 == 0) & (count > 0)
    measurement = np.isfinite(size) & (size > 0)
    all_fish, large_fish = Counter(), Counter()
    for sample, x, n in zip(
        bass.SampleID[quantity & measurement], size[quantity & measurement], count[quantity & measurement]
    ):
        all_fish[sample] += int(n)
        if x >= 457:
            large_fish[sample] += int(n)
    empty = set(valid.loc[valid.status.eq("empty"), "sample"])
    expected = set(valid.loc[valid.status.eq("detected"), "sample"])
    years = valid.date.str[:4].astype(int)
    checks = []
    for area in REACHES:
        for a, b in PERIODS:
            selected = set(valid.loc[valid.reach.eq(area) & years.between(a, b), "sample"])
            checks.append(
                dict(reach=area, years=[a, b], **agreement(selected, expected, empty, all_fish, large_fish))
            )
    assert sum(r["integrated"] for r in checks) == len(expected)
    passed = bool(measurement.all() and quantity.all() and all(r["same"] for r in checks))
    return dict(
        receipt=info,
        invalid_count=int((~quantity).sum()),
        invalid_size=int((~measurement).sum()),
        measured_samples=len(all_fish),
        measured=sum(all_fish.values()),
        large_samples=len(large_fish),
        large=sum(large_fish.values()),
        cells=checks,
        passed=passed,
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("folder", type=Path)
    result = reconcile(p.parse_args().folder)
    save(HERE / "length-check.json", result)
    print({k: v for k, v in result.items() if k not in ("receipt", "cells")})
    for row in result["cells"]:
        if row["n"]:
            print(row)
