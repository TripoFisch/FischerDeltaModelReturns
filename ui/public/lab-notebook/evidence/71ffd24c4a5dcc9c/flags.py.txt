"""Swap optical interpretations on the same Landsat footprints."""

import sys
from pathlib import Path

import numpy as np
import rasterio

assert (Path(sys.argv[1]) / "catalog.json").is_file()
sys.path[:0] = [
    str(Path(__file__).resolve().parents[1] / v)
    for v in ("delta_flood_front_20261230", "new_hope_outlet_20261230")
]

from fields import HERE, geometry, inputs, loss_rates, read
from forward import fit
from frame import (
    END,
    IDS,
    MID,
    START,
    block,
    imagery,
    inside,
    pixel_area,
    scale,
    tile,
    z,
)
from optics import masks
from shoreline import Terrain, score
from trial import Layer, digest, predict, write


def extract(day, metadata):
    # Prior study checks image digests, ancillary metadata and geometry.
    report, expected = masks(day, imagery.root, metadata)
    stem = report["item"]
    with rasterio.open(imagery.root / (stem + ".tif")) as src:
        lon, lat, a = imagery.read_pixels(src)
    with rasterio.open(imagery.root / (stem + "_cloud_qa.tif")) as src:
        _, _, b = imagery.read_pixels(src)
    x = np.floor((lon - block.lon0) * scale / block.dx).astype(int)
    y = np.floor((lat - block.lat0) * imagery.KY / block.dx).astype(int)
    valid = (x >= 0) & (x < block.nx) & (y >= 0) & (y < block.ny)
    ix = (x + y * block.nx)[valid]
    clear = ((a & 59) == 0) & ((b & 30) == 0)

    def count(flags):
        return np.bincount(ix, flags[valid], minlength=len(block.bed))[IDS].astype(int)

    all_px, good = count(np.ones_like(a)), count(clear)
    results = {}
    for support, use in [("matched", 2 * good >= all_px), ("whole", good == all_px)]:
        entries = {}
        for alg, wet in [("qa", (a & 128) != 0), ("ledaps", (b & 32) != 0)]:
            ratio = np.where(use, count(wet & clear) / np.maximum(good, 1), -1)
            marks = expected[support][alg]
            assert np.array_equal(marks[0], np.where(use, ratio > 0.5, -1))
            assert np.array_equal(marks[1], np.where(use, ratio >= 0.9, -1))
            entries[alg] = (ratio, marks)
        results[support] = entries
    return results


def run():
    info, _, times = inputs()
    assert info == read(HERE / "fields.json")
    assert (
        digest(HERE / "optics.py") == read(HERE / "optics.json")["sha256"]["optics.py"]
    )
    layer = Layer(z[inside], pixel_area, 1.0)
    t = Terrain()
    _, beds, _ = geometry()
    data = {d: extract(d, info) for d in (START, MID, END)}
    earlier = (times[MID] - times[START]).total_seconds()
    lead = (times[END] - times[MID]).total_seconds()
    rows = []
    for support in ("matched", "whole"):
        for phase in (0, 1):
            for source in ("qa", "ledaps"):
                (x, a), (y, b) = [data[d][support][source] for d in (START, MID)]
                learn = (x >= 0) & (y >= 0) & (tile == phase)
                groups = {
                    method: fit(beds[j], a[j], b[j], phase)
                    for j, method in enumerate(["majority", "core"])
                }
                groups["fraction"] = (
                    t.matching(x, learn),
                    t.matching(y, learn),
                    int(learn.sum()),
                )
                groups["lag"] = groups["majority"]
                out = {}
                for name, (h0, h1, n) in groups.items():
                    assert n == int(learn.sum())
                    obs = {"h0": h0, "h1": h1, "elapsed": earlier, "lead": lead}
                    out[name] = {}
                    for rule, fixed in (
                        ("fixed", loss_rates()["jones"][1]),
                        ("estimated", None),
                    ):
                        phi, tau = (0.15, 28) if name == "lag" else (0.0, 0)
                        state = predict(layer, obs, phi, tau, 0.75, fixed)
                        h = state["head_m"]
                        v = t.observed(h)
                        for target, (truth, _) in data[END][support].items():
                            use = (tile != phase) & (truth >= 0)
                            state[target] = score(v, truth, use, beds, h)
                        out[name][rule] = state
                rows.append(
                    {
                        "mask": support,
                        "phase": phase,
                        "training": source,
                        "n": n,
                        "methods": out,
                    }
                )
    return rows


def compare(rows):
    table = {}
    for name in ("core", "fraction", "lag"):
        for rule in ("fixed", "estimated"):
            gains = []
            for r in rows:
                for target in ("qa", "ledaps"):
                    trial = r["methods"][name][rule][target]
                    base = r["methods"]["majority"][rule][target]
                    gains.append(
                        [base[m] - trial[m] for m in ("absolute", "majority", "core")]
                    )
            valid = sum(f > 0 and m > 0 and c >= 0 for f, m, c in gains)
            table[name + "_" + rule] = {"wins": valid, "n": len(gains), "deltas": gains}
    return table


if __name__ == "__main__":
    records = run()
    result = compare(records)
    for key, counts in result.items():
        print(key, counts["wins"], counts["n"])
    for row in records:
        print(
            row["mask"],
            row["phase"],
            row["training"],
            row["n"],
            [
                round(row["methods"][m]["estimated"]["withdrawal_m3s"], 3)
                for m in ("majority", "fraction", "lag")
            ],
        )
    write(
        Path(sys.argv[2]) / "masks.json",
        {"rows": records, "tests": result, "hash": digest(HERE / "optics.json")},
    )
