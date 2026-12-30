"""Compare concurrent Landsat QA_PIXEL and SR_CLOUD_QA water flags."""

from datetime import datetime
import json
import numpy as np
import rasterio
from imagery import HERE, IDS, root, digest, read_pixels, BLOCK, KX, KY
from catalog import scenes
from storage import study, representation
from recession import level


def read(path):
    with rasterio.open(path) as ds:
        return read_pixels(ds)


def compare(item):
    name = item["id"]
    primary = root / (name + ".tif")
    check = root / (name + "_cloud_qa.tif")
    lon, lat, q = read(primary)
    x, y, led = read(check)
    assert np.array_equal(x, lon) and np.array_equal(y, lat)
    i = np.floor((lon - BLOCK.lon0) * KX / BLOCK.dx).astype(int)
    j = np.floor((lat - BLOCK.lat0) * KY / BLOCK.dx).astype(int)
    assert i.min() >= 0 and j.min() >= 0 and i.max() < BLOCK.nx and j.max() < BLOCK.ny
    index = i + j * BLOCK.nx

    def counts(flags):
        return np.bincount(index.ravel(), flags.ravel(), minlength=len(BLOCK.bed))[
            IDS
        ].astype(int)

    # Exclusive of fill/dilated/cloud/shadow/snow in QA_PIXEL, and cloud,
    # shadow, adjacent cloud or snow in the LEDAPS surface QA band.
    mask = ((q & 0b111011) == 0) & ((led & 0b11110) == 0)
    valid = counts(mask)
    ok = 2 * valid >= counts(np.ones_like(mask))
    qa_water = (q & 128) != 0
    ledaps_water = (led & 32) != 0
    images = {}
    common = dict(
        qa_sha256=digest(primary),
        ledaps_sha256=digest(check),
        usable=int(ok.sum()),
        matched_pixels=int(valid.sum()),
        split_pixels=int(counts(mask & (qa_water != ledaps_water)).sum()),
    )
    for method, labels in (("qa", qa_water), ("ledaps", ledaps_water)):
        wet = counts(mask & labels)
        images[method] = np.stack([np.where(ok, wet * 2 > valid, -1)])
        common[method] = int((images[method] == 1).sum())
    common["both_water"] = int(((images["qa"] == 1) & (images["ledaps"] == 1)).sum())
    return common, images


def main():
    dates = ["1986-03-21", "1986-04-06", "1986-04-22", "1986-05-24"]
    selected = {item["properties"]["datetime"][:10]: item for item in scenes}
    out = dict(dates={}, comparison={})
    storage = {"qa": {}, "ledaps": {}}
    for day in dates:
        row, images = compare(selected[day])
        out["dates"][day] = row
        print(day, row)
        for method in storage:
            storage[method][day] = images[method]
    if all(10 * out["dates"][day]["usable"] >= 9 * len(IDS) for day in dates[:3]):
        for method, data in storage.items():
            records = {day: data[day] for day in dates[:3]}
            matched = np.logical_and.reduce([v[0] >= 0 for v in records.values()])
            first, last = dates[0], dates[2]
            sec = (
                datetime.fromisoformat(selected[last]["properties"]["datetime"])
                - datetime.fromisoformat(selected[first]["properties"]["datetime"])
            ).total_seconds()
            fitted = {day: np.where(matched, v, -1) for day, v in records.items()}
            row = dict(complete=int(matched.sum()))
            for label, fine in (("coarse", False), ("fine", True)):
                scores = study(fine, 0, fitted)[dates[1]]
                thresholds, curve = representation(fine)
                change = np.array(
                    [
                        curve.volume(level(thresholds, fitted[day][0]))
                        for day in [first, last]
                    ]
                )
                row[label] = dict(
                    scores=scores, net_m3_s=float((change[0] - change[1]) / sec)
                )
                print(
                    method,
                    label,
                    int(matched.sum()),
                    row[label]["net_m3_s"],
                    scores["scores"],
                )
            out["comparison"][method] = row
    (HERE / "mask.json").write_text(json.dumps(out, indent=2, allow_nan=False) + "\n")


if __name__ == "__main__":
    main()
