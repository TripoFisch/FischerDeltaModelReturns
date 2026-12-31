"""Fetch small public USDA NAIP images from CDFW for visual review only."""

import argparse
import hashlib
import json
from io import BytesIO
from pathlib import Path
from urllib.parse import urlencode
from urllib.request import urlopen

from PIL import Image
from pyproj import Transformer

ROOT = "https://gis.wildlife.ca.gov/images/rest/services/Base_Remote_Sensing/NAIP_2022/ImageServer/exportImage"

# Bounding boxes are fixed before visual inspection. lon, lat, ground width in m.
SITES = {
    "railroad": (-121.54019778, 37.94017361, 1584),
    "MDM": (-121.533, 37.94278, 1152),
    "VCU": (-121.53001, 37.870945, 1152),
    "OBI": (-121.574174, 37.969227, 1152),
    "GLC": (-121.5465, 37.82, 1152),
    "ccw": (-121.5405, 37.86782, 1584),
    "cccoldr": (-121.5719, 37.8910, 1920),
}


def collect(folder):
    project = Transformer.from_crs(4326, 26910, always_xy=True)
    folder.mkdir(exist_ok=False)
    meta = {}
    for name, (lon, lat, width) in SITES.items():
        x, y = project.transform(lon, lat)
        bbox = [
            round(v, 3)
            for v in (x - width / 2, y - width / 3, x + width / 2, y + width / 3)
        ]
        query = urlencode(
            {
                "bbox": ",".join(map(str, bbox)),
                "bboxSR": 26910,
                "imageSR": 26910,
                "size": "864,576",
                "format": "jpg",
                "f": "image",
            },
            safe=",",
        )
        url = ROOT + "?" + query
        with urlopen(url, timeout=20) as stream:
            data = stream.read(500_001)
        if len(data) > 500_000:
            raise ValueError("Image too large")
        with Image.open(BytesIO(data)) as im:
            if im.format != "JPEG" or im.size != (864, 576):
                raise ValueError("Unexpected response")
            im.verify()
        (folder / f"{name}.jpg").write_bytes(data)
        meta[name] = {
            "url": url,
            "bounds_26910_m": bbox,
            "bytes": len(data),
            "sha256": hashlib.sha256(data).hexdigest(),
        }
        print(name, len(data))
    (folder / "aerial.json").write_text(
        json.dumps(meta, indent=2, sort_keys=True) + "\n"
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("folder", type=Path)
    collect(p.parse_args().folder)
