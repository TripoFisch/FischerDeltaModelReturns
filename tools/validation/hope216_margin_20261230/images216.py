"""Public Landsat footprints on an established cross-Delta grid."""

import logging, sys
from time import sleep
import numpy as np
from scipy.ndimage import distance_transform_edt
from sources216 import CACHE, HERE, YEARS, catalog, read, digest, report

LEGACY = HERE.parent / "delta_flood_lift_20261230"
sys.path.append(str(LEGACY))
from fetch import image

FRAME = read(LEGACY / "sources.json")["grid"]
CROP = np.s_[57:123, 40:140]
BANDS = ("green", "swir16", "qa_radsat")


def selected():
    for yr in YEARS:
        for item in catalog(yr)[0]:
            assert item["id"][:4] in ("LC08", "LC09")
            assert item["id"][10:16] == "044033"
            yield item


def path(item, band):
    return CACHE / (item["id"] + ("" if band == "qa_pixel" else "-" + band) + ".npz")


def raster(item, band):
    source = path(item, band)
    with np.load(source, allow_pickle=False) as f:
        data = f["qa"]
        assert data.shape == (181, 181) and data.dtype == np.uint16
        assert f["transform"].tolist() == FRAME["affine"]
    info = item["assets"][band]
    assert "?" not in info["href"]
    return data, dict(sha256=digest(source), href=info["href"])


def masks(item):
    q, meta = raster(item, "qa_pixel")
    clear = (q & 63) == 0
    buffered = distance_transform_edt(np.pad(clear, 1))[1:-1, 1:-1] > 2
    return clear[CROP], buffered[CROP], ((q & 128) != 0)[CROP], meta


def spectral(item):
    parts = {}
    support = np.ones((66, 100), bool)
    receipt = {}
    for tag in BANDS:
        r, info = raster(item, tag)
        receipt[tag] = info
        if tag == "qa_radsat":
            support &= r[CROP] == 0
        else:
            meta = item["assets"][tag]["raster:bands"][0]
            assert (
                meta["scale"] == 0.0000275
                and meta["offset"] == -0.2
                and meta["nodata"] == 0
            )
            value = r[CROP].astype(float) * meta["scale"] + meta["offset"]
            support &= (value >= 0) & (value <= 1)
            parts[tag] = value
    g, s = parts.values()
    return support & (g + s > 0), g > s, receipt


def acquire(kind):
    logging.disable(logging.CRITICAL)
    for item in selected():
        if kind == "spectral":
            if not path(item, "qa_pixel").is_file():
                continue
            if masks(item)[0].mean() < 0.65:
                continue
            assets = BANDS
        else:
            assets = ("qa_pixel",)
        for asset in assets:
            if path(item, asset).exists():
                continue
            try:
                image(item, CACHE, asset)
                if asset == "qa_pixel":
                    print(
                        "coverage", round(float(masks(item)[0].mean()), 3), flush=True
                    )
                sleep(0.4)
            except (OSError, ValueError, RuntimeError, KeyError) as e:
                print(
                    item["id"],
                    asset,
                    type(e).__name__,
                    getattr(e, "code", None),
                    flush=True,
                )
                if getattr(e, "code", None) == 429:
                    return


def assess():
    stage = read(HERE / "stage.json")
    at_time = {r["item"]: r for r in stage["rows"] if r["item"] != "field"}
    results = {}
    for item in selected():
        key = item["id"]
        raw = at_time[key]
        row = results[key] = dict(
            stage=raw.get("height_ft", {}).get("supported", False),
            utc=raw["when"],
            eligible=False,
        )
        if not path(item, "qa_pixel").exists():
            continue
        clear, buffered, water, rcpt = masks(item)
        row.update(source=rcpt, clear=int(clear.sum()), buffered=int(buffered.sum()))
        if clear.mean() < 0.65:
            continue
        row.update(eligible=bool(row["stage"]), water=int((water & clear).sum()))
        if all(path(item, k).exists() for k in BANDS):
            phys, alt, record = spectral(item)
            row["bands"] = record
            row["overlap"] = {}
            for label, mask in [("both", clear & phys), ("buffer", buffered & phys)]:
                row["overlap"][label] = dict(
                    observed=int(mask.sum()),
                    qa=int((mask & water).sum()),
                    spectral=int((mask & alt).sum()),
                    disagree=int((mask & (alt != water)).sum()),
                )
    assert len(results) == 38
    return dict(
        previous_grid=FRAME,
        source_hash=digest(LEGACY / "fetch.py"),
        stages=digest(HERE / "stage.json"),
        scenes=results,
    )


if __name__ == "__main__":
    assert __debug__
    if "fetch" in sys.argv:
        acquire("spectral" if "spectral" in sys.argv else "qa")
    else:
        out = assess()
        for k, v in out["scenes"].items():
            print(v["utc"][:10], v.get("clear"), v.get("water"), v.get("eligible"))
        report(out, "scenes")
