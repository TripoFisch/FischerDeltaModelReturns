"""Pair two optical masks and compare the same terrain on consecutive images."""

import sys
from pathlib import Path

import numpy as np
import rasterio
from address import digest, save
from fields import FIRST, HERE, PAIRS, PARTIAL, PRIMARY, geometry, inputs, read
from forward import run
from frame import END, EVENT, IDS, MID, START, block, imagery, scale
from scipy.ndimage import distance_transform_edt

DAYS = (FIRST, START, PARTIAL[0], MID, END)
EXTRA = {
    FIRST: "61529865332f8953c2fc07cd6568a35f9876893937c52f0d86b8360ac3b88aca",
    PARTIAL[0]: "57e53c4d40e8fb0b633bee3bb9516b50837419f35ed6b3bea52dd6480fec2a68",
}
MASKS = ("matched", "whole", "buffer")


def masks(day, cache, metadata):
    receipt = metadata["photos"][day]
    item = next(x for x in imagery.scenes if x["id"] == receipt["item"])
    basename = item["id"]
    base = imagery.root / (basename + ".tif")
    alternate = (cache if day in EXTRA else imagery.root) / (basename + "_cloud_qa.tif")
    assert digest(base) == receipt["sha256"]
    expected = (
        EXTRA[day]
        if day in EXTRA
        else read(EVENT / "mask.json")["dates"][day]["ledaps_sha256"]
    )
    assert digest(alternate) == expected
    with rasterio.open(base) as src, rasterio.open(alternate) as check:
        lon, lat, a = imagery.read_pixels(src)
        x, y, b = imagery.read_pixels(check)
        assert np.array_equal(lon, x) and np.array_equal(lat, y)
        assert np.allclose([30.0, 30.0], check.res)
    i = np.floor((lon - block.lon0) * scale / block.dx).astype(int)
    j = np.floor((lat - block.lat0) * imagery.KY / block.dx).astype(int)
    valid = (i >= 0) & (j >= 0) & (i < block.nx) & (j < block.ny)
    locations = (i + j * block.nx)[valid]

    def count(values):
        return np.bincount(locations, values[valid], minlength=len(block.bed))[
            IDS
        ].astype(int)

    common = ((a & 59) == 0) & ((b & 30) == 0)
    # Explicit padding with invalid pixels prevents one-sided image-edge clearance.
    margin = distance_transform_edt(np.pad(common, 1))[1:-1, 1:-1] > 2
    total = count(np.ones_like(a))
    obs = {"qa": (a & 128) != 0, "ledaps": (b & 32) != 0}
    labels = {}
    href = item["assets"]["cloud_qa"]["href"]
    assert "?" not in href
    report = {
        "item": basename,
        "source": href,
        "sha256": expected,
        "qa_sha256": receipt["sha256"],
        "support": {},
    }
    for name in MASKS:
        clear = margin if name == "buffer" else common
        good = count(clear)
        eligible = (2 * good >= total) if name == "matched" else good == total
        labels[name] = {}
        for algorithm, flag in obs.items():
            wet = count(clear & flag)
            labels[name][algorithm] = np.stack(
                [
                    np.where(eligible, c.astype(int), -1)
                    for c in (2 * wet > good, 10 * wet >= 9 * good)
                ]
            )
        qa = labels[name]["qa"]
        led = labels[name]["ledaps"]
        report["support"][name] = {
            "usable": int(eligible.sum()),
            "eligible_pixels": int(good[eligible].sum()),
            "disagreements": int(
                count(clear & (obs["qa"] != obs["ledaps"]))[eligible].sum()
            ),
            "qa_wet": int((qa[0] == 1).sum()),
            "ledaps_wet": int((led[0] == 1).sum()),
            "split_cells": int((qa[0] != led[0]).sum()),
        }
    return report, labels


def transitions(a, b, c):
    valid = (a >= 0) & (b >= 0) & (c >= 0)
    code = a[valid] * 4 + b[valid] * 2 + c[valid]
    freq = np.bincount(code, minlength=8)
    # Every sequence with a dry-to-wet step conflicts with a falling level.
    errors = sum(int(freq[j]) for j in [1, 2, 3, 5])
    counters = {f"{i:03b}": int(x) for i, x in enumerate(freq)}
    assert sum(counters.values()) == valid.sum()
    return {
        "cells": int(valid.sum()),
        "counts": counters,
        "min_receding_misses": errors,
        "temporary_dry": counters["101"],
        "temporary_wet": counters["010"],
    }


def scan(labels):
    result = {}
    for idx, name in enumerate(("majority", "core")):
        result[name] = {}
        for sample, days in (
            ("partial", (START, PARTIAL[0], MID)),
            ("broad", (START, MID, END)),
        ):
            result[name][sample] = transitions(*(labels[d][idx] for d in days))
    return result


def main(cache):
    metadata, raw, times = inputs()
    assert metadata == read(HERE / "fields.json")
    prior = read(HERE / "verified.json")
    for k, h in prior["sha256"].items():
        assert digest(HERE / k) == h
    common = {}
    store = {}
    for d in DAYS:
        common[d], store[d] = masks(d, cache, metadata)
        print(d, common[d]["support"]["matched"])
    inventory = {"qa_original": scan(raw)}
    for mask in MASKS:
        for alg in ("qa", "ledaps"):
            inventory[mask + "_" + alg] = scan({d: store[d][mask][alg] for d in DAYS})
    for key, all_labels in inventory.items():
        print(
            key,
            [
                (entry["cells"], entry["temporary_dry"], entry["temporary_wet"])
                for part in all_labels.values()
                for entry in part.values()
            ],
        )
    model, beds, curve = geometry()
    replays = {}
    for pair in PAIRS[:2]:
        target = PRIMARY[pair[1]]
        trio = (*pair, target)
        ok = all(
            common[d]["support"]["matched"]["usable"] * 10 >= 9 * len(IDS) for d in trio
        )
        details = {"matched_coverage": ok, "scores": {}}
        if ok:
            for algorithm in ("qa", "ledaps"):
                for field, threshold in enumerate(beds):
                    images = {d: store[d]["matched"][algorithm][field] for d in trio}
                    trial = run(model, threshold, curve, images, times, pair)
                    key = algorithm + ("_majority" if field == 0 else "_core")
                    details["scores"][key] = trial
                    print(
                        key,
                        pair[1],
                        {k: v[target]["error"] for k, v in trial["combined"].items()},
                    )
        replays[pair[1]] = details
    proof = {
        "receipts": common,
        "transitions": inventory,
        "paired_replays": replays,
        "sha256": {
            k: digest(HERE / k)
            for k in ("optics.md", "extra.py", "optics.py", "verified.json")
        },
    }
    save(HERE / "optics.json", proof)


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Enable assertions")
    main(Path(sys.argv[2]))
