"""Extract native EMODnet mean bathymetry WCS tiles over the two corridors."""

import subprocess
import urllib.parse

import numpy as np
import tifffile
from fetch import DATA

BOXES = {"scheldt": (3.60, 51.42, 4.26, 51.72), "strait": (28.91, 40.95, 29.23, 41.30)}


def load(key):
    a, b, c, d = BOXES[key]
    f = DATA / (key + ".tif")
    if not f.exists():
        params = {
            "service": "WCS",
            "version": "2.0.1",
            "request": "GetCoverage",
            "coverageid": "emodnet__mean",
            "subset": [f"Lat({b},{d})", f"Long({a},{c})"],
            "format": "image/tiff",
        }
        url = "https://ows.emodnet-bathymetry.eu/wcs?" + urllib.parse.urlencode(
            params, doseq=True
        )
        v = subprocess.run(
            ["curl", "-fsSL", "--max-time", "45", "--retry", "1", url],
            check=True,
            capture_output=True,
        )
        if v.stdout[:2] not in (b"II", b"MM"):
            raise ValueError(v.stdout[-510:])
        f.write_bytes(v.stdout)
    with tifffile.TiffFile(f) as image:
        arr = image.asarray().astype(float)
        geo = image.geotiff_metadata
        print(
            key,
            arr.shape,
            np.nanpercentile(arr, [0, 20, 50, 90, 100]),
            geo["ModelTransformation"][:2],
        )
    return arr, geo


if __name__ == "__main__":
    for key in BOXES:
        load(key)
