"""Use the original public catalog snapshots for the other sensor."""

import json
import logging
import sys
from pathlib import Path

import numpy as np
import rasterio
from fetch import digest, image
from score import D as PREVIOUS

D = Path(__file__).resolve().parent
SUB = np.s_[57:123, 40:140]
BANDS = ("green", "swir16", "nir08", "qa_radsat")


def collection(source):
    row = json.loads((PREVIOUS / "sources.json").read_bytes())
    support = json.loads((PREVIOUS / "support.json").read_bytes())["100-0"]["support"]
    for year in (2006, 2011):
        folder = source if year == 2011 else source / str(year)
        for name, h in row[str(year)]["sha256"].items():
            assert digest(folder / name) == h
        catalog = json.loads((folder / "catalog.json").read_bytes())
        assert not any(item.get("rel") == "next" for item in catalog["links"])
        for item in sorted(catalog["features"], key=lambda v: v["id"]):
            if not item["id"].startswith("LE07"):
                continue
            d = item["properties"]["datetime"][:10]
            assert d.startswith(str(year)) and int(d[5:7]) <= 5 and d not in support
            yield d, item


def visible(file):
    qa = np.load(file)
    assert qa["qa"].shape == (181, 181)
    assert (
        qa["transform"].tolist()
        == json.loads((PREVIOUS / "sources.json").read_bytes())["grid"]["affine"]
    )
    return (qa["qa"][SUB] & 59) == 0


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Enable assertions")
    logging.disable(logging.CRITICAL)
    source, target = map(Path, sys.argv[1:])
    assert (
        target.is_dir()
        and not target.resolve().is_relative_to(D.parents[2])
        and target.resolve() != source.resolve()
    )
    for d, item in collection(source):
        try:
            image(item, target)
            frac = visible(target / (item["id"] + ".npz")).mean()
            print(d, round(frac, 3), flush=True)
            if frac >= 0.65:
                for band in BANDS:
                    image(item, target, band)
        except (OSError, KeyError, ValueError, rasterio.errors.RasterioError) as e:
            print(type(e).__name__, d, flush=True)
