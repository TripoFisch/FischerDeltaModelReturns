"""Fetch small public thermal windows. Do not log temporary signed locations."""

import json
import logging
import sys
from pathlib import Path
from urllib.parse import urlencode
from urllib.request import urlopen

import numpy as np
import rasterio
from address import save
from fields import read
from frame import EVENT, imagery
from precip import HERE, digest
from windows import DATES, PREFIX, SIGN, region

BANDS = {
    "trad": ("watt/steradian/square_meter/micrometer", 0.001, -9999),
    "lwir": ("kelvin", 0.00341802, 0),
    "qa": ("kelvin", 0.01, -9999),
    "cdist": ("kilometer", 0.01, -9999),
}


def collect(folder, online=False):
    assert folder.is_dir() and not folder.resolve().is_relative_to(HERE.parents[2])
    assert (
        digest(imagery.root / "catalog.json")
        == read(EVENT / "imagery.json")["catalog_sha256"]
    )
    results = {}
    for day in DATES:
        item = next(
            x for x in imagery.scenes if x["properties"]["datetime"][:10] == day
        )
        assert item["assets"]["lwir"]["gsd"] == 120
        view, transform, crs = region(item)
        layers = {}
        for key, assumed in BANDS.items():
            entry = item["assets"][key]
            spec = entry["raster:bands"][0]
            assert (spec["unit"], spec["scale"], spec["nodata"]) == assumed
            assert spec.get("offset", 0) == (149 if key == "lwir" else 0)
            assert spec["spatial_resolution"] == 30
            href = entry["href"]
            assert href.startswith(PREFIX) and "?" not in href
            dest = folder / f"{day}-{key}.npy"
            if not dest.exists() and online:
                try:
                    with urlopen(
                        SIGN + "?" + urlencode({"href": href}), timeout=10
                    ) as resp:
                        signed = json.load(resp)["href"]
                    assert signed.split("?")[0] == href
                    with (
                        rasterio.Env(
                            GDAL_DISABLE_READDIR_ON_OPEN="EMPTY_DIR",
                            GDAL_HTTP_CONNECTTIMEOUT=7,
                            GDAL_HTTP_TIMEOUT=12,
                            GDAL_HTTP_MAX_RETRY=0,
                        ),
                        rasterio.open("/vsicurl/" + signed) as band,
                    ):
                        assert band.crs == crs and band.transform == transform
                        values = band.read(1, window=view)
                        assert values.dtype.name == spec[
                            "data_type"
                        ] and values.shape == (view.height, view.width)
                    with dest.open("xb") as f:
                        np.save(f, values, allow_pickle=False)
                except (OSError, rasterio.errors.RasterioError, RuntimeError) as error:
                    print("Unavailable", day, key, type(error).__name__, flush=True)
                    raise SystemExit(1) from None
            layers[key] = {"source": href, "spec": spec, "sha256": digest(dest)}
            if online:
                print(day, key, layers[key]["sha256"][:12], flush=True)
        results[day] = {
            "item": item["id"],
            "window": dict(view.todict()),
            "crs": crs.to_string(),
            "bands": layers,
        }
    return results


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Enable assertions")
    logging.disable(logging.CRITICAL)
    root = Path(sys.argv[2])
    save(root / "thermal-receipt.json", collect(root, sys.argv[3:] == ["fetch"]))
