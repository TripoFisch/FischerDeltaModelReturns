"""Read public elevation catalogues, preserving metadata outside version control."""

import json
import re
import sys
from pathlib import Path
from urllib.parse import urlencode
from urllib.request import Request, urlopen

ROOT = Path(sys.argv[1])
assert ROOT.is_dir() and not ROOT.resolve().is_relative_to(
    Path(__file__).resolve().parents[3]
)
USGS = "https://tnmaccess.nationalmap.gov/api/v1/products?"
NOAA = "https://coast.noaa.gov/htdata/raster2/elevation/"
BBOX = "-121.51,38.19,-121.41,38.27"


def endpoint(dataset):
    return USGS + urlencode(
        dict(datasets=dataset, bbox=BBOX, max=100, outputFormat="JSON")
    )


def read(url, name, cap=4_000_000):
    dest = ROOT / name
    if not dest.exists():
        assert url.startswith(
            (
                "https://tnmaccess.nationalmap.gov/",
                "https://prd-tnm.s3.amazonaws.com/",
                "https://coast.noaa.gov/",
                "https://noaa-nos-coastal-lidar-pds.s3.amazonaws.com/",
            )
        )
        with urlopen(
            Request(url, headers={"User-Agent": "Sturgeon research"}), timeout=18
        ) as fd:
            raw = fd.read(cap)
            assert len(raw) < cap and b"sig=" not in raw.lower()
        with dest.open("xb") as f:
            f.write(raw)
    return dest.read_bytes()


if __name__ == "__main__":
    for key, dataset in (
        ("dem", "Digital Elevation Model (DEM) 1 meter"),
        ("lidar", "Lidar Point Cloud (LPC)"),
    ):
        try:
            items = json.loads(read(endpoint(dataset), key + ".json"))
            print(
                key,
                items["total"],
                sorted(set(v["title"] for v in items["items"]))[:9],
                flush=True,
            )
            if key == "dem":
                for item in items["items"]:
                    print(item["downloadURL"])
        except (ValueError, KeyError, AssertionError, OSError) as e:
            print(key, type(e).__name__, getattr(e, "code", None), flush=True)
    try:
        raw = read(NOAA, "dem.html")
        print(
            "NOAA",
            len(raw),
            [
                s[:180]
                for s in raw.decode().splitlines()
                if re.search(r"delta|sacra|joaquin|hayes|sfbay|ca_", s, re.I)
            ][:19],
        )
    except (ValueError, KeyError, AssertionError, OSError) as e:
        print("NOAA", type(e).__name__, getattr(e, "code", None))
