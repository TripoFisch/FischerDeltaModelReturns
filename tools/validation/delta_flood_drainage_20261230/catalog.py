"""Local catalog requests only. Do not request point-cloud tiles."""

import json
import sys
from pathlib import Path
from urllib.parse import urlencode
from urllib.request import urlopen

BBOX = "-121.664,38.667,-121.625,38.688"
API = "https://tnmaccess.nationalmap.gov/api/v1/products?"
DATA = {
    "lidar": "Lidar Point Cloud (LPC)",
    "dem": "Digital Elevation Model (DEM) 1 meter",
}


def query(dataset):
    return API + urlencode(
        {"datasets": dataset, "bbox": BBOX, "max": 100, "outputFormat": "JSON"}
    )


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Enable assertions")
    root = Path(sys.argv[1])
    assert root.is_dir() and not root.resolve().is_relative_to(
        Path(__file__).resolve().parents[3]
    )
    for label, dataset in DATA.items():
        p = root / (label + ".json")
        if not p.exists():
            try:
                with urlopen(query(dataset), timeout=12) as a:
                    b = a.read(5000000)
                assert len(b) < 5000000 and "items" in json.loads(b)
                with p.open("xb") as f:
                    f.write(b)
            except (ValueError, OSError, AssertionError) as e:
                print(label, type(e).__name__, str(e)[:90])
                continue
        record = json.loads(p.read_bytes())
        print(label, record.get("total"), len(record["items"]), flush=True)
        for v in record["items"][:4]:
            print(v["title"], v["downloadURL"])
        if len(record["items"]):
            print(str(record["items"][0])[:1700])
