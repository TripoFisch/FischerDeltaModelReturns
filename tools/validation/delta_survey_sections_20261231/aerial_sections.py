"""Request two bounded, instrument-centred aerial views for visual inspection."""
import argparse
import hashlib
from io import BytesIO
import json
from pathlib import Path
import time
from urllib.parse import urlencode
from urllib.request import urlopen

from PIL import Image
from pyproj import Transformer

HERE = Path(__file__).resolve().parent
PRIOR = HERE.parent / "delta_cross_site_20261231/receipt.json"
NAIP = "https://gis.wildlife.ca.gov/images/rest/services/Base_Remote_Sensing/NAIP_2022/ImageServer/exportImage"
USGS = "https://basemap.nationalmap.gov/arcgis/rest/services/USGSImageryOnly/MapServer/export"


def collect(folder):
    folder.mkdir(exist_ok=False)
    lookup = json.loads(PRIOR.read_bytes())["mapping"]
    projection = Transformer.from_crs(4326, 26910, always_xy=True)
    info = {}
    for site, width in (("SSI", 2400), ("TPP", 480)):
        point = lookup[site]["point"]
        x, y = projection.transform(*point)
        height = 2 * width / 3
        west, east = x - width / 2, x + width / 2
        south, north = y - height / 2, y + height / 2
        query = urlencode({"bbox": f"{west:.3f},{south:.3f},{east:.3f},{north:.3f}",
                           "bboxSR": 26910, "imageSR": 26910, "size": "1200,800",
                           "format": "jpg", "f": "image"}, safe=",")
        info[site] = {"centre": point, "width_m": width, "views": {}}
        for key, base in (("naip", NAIP), ("usgs", USGS)):
            url = base + "?" + query
            try:
                with urlopen(url, timeout=30) as f:
                    data = f.read(5000001)
                with Image.open(BytesIO(data)) as im:
                    if im.format != "JPEG" or im.size != (1200, 800):
                        raise ValueError("unexpected raster")
                    im.verify()
                path = folder / f"{site}-{key}.jpg"
                path.write_bytes(data)
                item = {"sha256": hashlib.sha256(data).hexdigest(), "bytes": len(data)}
            except (OSError, ValueError) as err:
                item = {"error": type(err).__name__}
            info[site]["views"][key] = {"url": url, "received": int(time.time()), **item}
            print(site, key, item, flush=True)
    (folder / "imagery.json").write_text(json.dumps(info, indent=2, sort_keys=True) + "\n")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("folder", type=Path)
    collect(p.parse_args().folder)
