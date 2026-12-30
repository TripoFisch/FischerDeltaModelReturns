"""Independent arithmetic on the same Landsat scene. This does not fit a rate."""

import sys
from pathlib import Path

import numpy as np
import rasterio
from address import digest, save
from fields import HERE, read
from frame import IDS, MID, START, block, imagery, scale
from optics import EXTRA, transitions
from scipy.ndimage import distance_transform_edt
from windows import BANDS, DATES, record

PIN = {
    (
        "1986-03-30",
        "green",
    ): "fb421d0733e3fee6e161ae75aa5f92300dbc9b7bbf29fff35eae6097a501635d",
    (
        "1986-03-30",
        "swir16",
    ): "b17b026c029954a595373bed439345b20f8b45b2e535e6b1c2bee608c9d218b4",
    (
        "1986-03-21",
        "green",
    ): "058e0e03074684d84f0552d5d00c22a1fd0ffc2bb466c17bbad32e8b052386e0",
    (
        "1986-03-21",
        "swir16",
    ): "5f9a3dbeac6b0799b33153dec333d4c4dca717b3e9dfb7c351a52b0710a01f65",
    (
        "1986-04-06",
        "green",
    ): "2f1e9dbb87e3071258e52a1670a5b909593a7815ff553202af604b27d159d114",
    (
        "1986-04-06",
        "swir16",
    ): "31208f7d5880ab4cd60107ac6d1edc883f08b947b2b5262c34d27f9fd35ff4fa",
}


def data(day, cache, receipt):
    arrays = {}
    sources = {}
    nofill = True
    for name in BANDS:
        path = cache / (day + "-" + name + ".npy")
        if not path.exists():
            raise FileNotFoundError(name)
        source = record(day, name, cache)
        assert source["sha256"] == digest(path) == PIN[day, name]
        sources[name] = source
        meta = source["bands"]
        dn = np.load(path, allow_pickle=False)
        nofill = nofill & (dn != meta["nodata"])
        arrays[name] = dn.astype(float) * meta["scale"] + meta["offset"]
    basename = receipt["item"]
    base = imagery.root / (basename + ".tif")
    pair = (cache if day in EXTRA else imagery.root) / (basename + "_cloud_qa.tif")
    assert digest(base) == receipt["qa_sha256"] and digest(pair) == receipt["sha256"]
    with rasterio.open(base) as src, rasterio.open(pair) as alt:
        lon, lat, a = imagery.read_pixels(src)
        x, y, b = imagery.read_pixels(alt)
        assert np.array_equal(x, lon) and np.array_equal(y, lat)
    i = np.floor((lon - block.lon0) * scale / block.dx).astype(int)
    j = np.floor((lat - block.lat0) * imagery.KY / block.dx).astype(int)
    active = (i >= 0) & (j >= 0) & (i < block.nx) & (j < block.ny)
    loc = (i + j * block.nx)[active]

    def count(v):
        return np.bincount(loc, v[active], minlength=len(block.bed))[IDS].astype(int)

    good = ((a & 59) == 0) & ((b & 30) == 0)
    margin = distance_transform_edt(np.pad(good, 1))[1:-1, 1:-1] > 2
    total = count(np.ones_like(a))
    g, s = arrays["green"], arrays["swir16"]
    assert a.shape == g.shape == s.shape
    physical = (g >= 0) & (s >= 0) & (g <= 1) & (s <= 1)
    support = nofill & ((g + s) > 0)
    nd = np.divide(g - s, g + s, out=np.zeros_like(g), where=support)
    maps = {}
    stats = {}
    for mode in ["matched", "buffer"]:
        common = good if mode == "matched" else margin
        available = count(common)
        use = 2 * available >= total if mode == "matched" else available == total
        assert int(use.sum()) == receipt["support"][mode]["usable"]
        targets = {"qa": (a & 128) != 0, "ledaps": (b & 32) != 0}
        for screen, ok in [("physical", support & physical), ("positive_sum", support)]:
            tag = mode + "_" + screen
            keep = common & ok
            usable = count(keep)
            accept = use & (2 * usable >= total)
            flags = {
                **targets,
                **{
                    name: nd > lim
                    for name, lim in (("zero", 0.0), ("low", -0.1), ("high", 0.1))
                },
            }
            labels = {
                k: np.where(accept, (2 * count(keep & v) > usable).astype(int), -1)
                for k, v in flags.items()
            }
            split = labels["qa"] != labels["ledaps"]
            info = {
                "cells": int(accept.sum()),
                "raw_clear_pixels": int(available[use].sum()),
                "supported_pixels": int(usable[accept].sum()),
                "invalid_reflectance": int(
                    count(common & nofill & ~physical)[use].sum()
                ),
                "wet": {k: int(sum(v == 1)) for k, v in labels.items()},
                "split": int(split.sum()),
                "agrees_at_split": {},
            }
            for key in ("zero", "low", "high"):
                qa = int(np.sum(split & (labels[key] == labels["qa"])))
                led = int(np.sum(split & (labels[key] == labels["ledaps"])))
                assert qa + led == int(split.sum())
                info["agrees_at_split"][key] = {"qa": qa, "ledaps": led}
            maps[tag] = labels
            stats[tag] = info
    return {"sources": sources, "scores": stats}, maps


def main(cache):
    receipts = read(HERE / "optics.json")
    days = {}
    results = {}
    for day in DATES:
        results[day], days[day] = data(day, cache, receipts["receipts"][day])
        print(day, results[day]["scores"]["matched_physical"])
    seq = {}
    for tag in days[START]:
        seq[tag] = {
            k: transitions(
                days[START][tag][k], days[DATES[0]][tag][k], days[MID][tag][k]
            )
            for k in days[START][tag]
        }
        print(tag, {k: (v["cells"], v["temporary_dry"]) for k, v in seq[tag].items()})
    save(
        HERE / "spectral.json",
        {
            "days": results,
            "sequences": seq,
            "sha256": {
                n: digest(HERE / n)
                for n in ("spectral.md", "spectral.py", "windows.py", "optics.json")
            },
        },
    )


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Enable assertions")
    main(Path(sys.argv[2]))
