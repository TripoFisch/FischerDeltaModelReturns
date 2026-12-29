"""DWR late summer 2025 post-restoration *surface*. Water elevations are NOT depths."""

import os, sys, json, hashlib
from pathlib import Path
import requests, rasterio
import numpy as np
from sherman import SCR, save
from pyproj import Transformer

SERVER = "https://gis.water.ca.gov/arcgisimg/rest/services/elevation/SFBay_Delta_Zone3_Hydroflattened_2025_LIDAR/ImageServer"
ft = 1200 / 3937
URL = "https://publish.data.ca.gov/dataset/2025-san-francisco-bay-delta-lidar"
BOUNDS = (630325, 4231380, 633425, 4235280)


def fetch():
    r = requests.get(SERVER, params={"f": "pjson"}, timeout=35)
    r.raise_for_status()
    spec = r.json()
    print(
        spec.get("spatialReference"), spec.get("pixelType"), spec.get("maxImageWidth")
    )
    assert "NAVD88" in spec["serviceDescription"] or "NAVD88" in spec["description"]
    receipts = {
        "url": SERVER,
        "source": URL,
        "description": spec["serviceDescription"],
        "grid": spec.get("spatialReference"),
    }
    params = dict(
        bbox=",".join(map(str, BOUNDS)),
        bboxSR=26910,
        imageSR=26910,
        size="1550,1950",
        format="tiff",
        pixelType="F32",
        interpolation="RSP_NearestNeighbor",
        f="image",
    )
    r = requests.get(SERVER + "/exportImage", params=params, timeout=110)
    r.raise_for_status()
    if r.content[:2] not in (b"II", b"MM"):
        raise ValueError(r.text[:220])
    file = SCR / "westgate25.tif"
    file.write_bytes(r.content)
    with rasterio.open(file) as src:
        assert src.crs.to_epsg() == 26910
        z = src.read(1, masked=True).astype(float).filled(np.nan)
        print(src.bounds, src.crs, src.transform, src.nodata, z.shape, flush=True)
        valid = np.isfinite(z) & (np.abs(z) < 500)
        print(
            valid.mean(), np.percentile(z[valid], [2, 50, 98]) if valid.any() else None
        )
        receipts.update(
            query=r.url,
            digest=hashlib.sha256(r.content).hexdigest(),
            shape=z.shape,
            transform=list(src.transform),
            data_sha=hashlib.sha256(z.astype("<f4").tobytes()).hexdigest(),
            valid=int(valid.sum()),
        )
        save("walnut-dwr-gate.json", receipts)


if __name__ == "__main__":
    fetch()
