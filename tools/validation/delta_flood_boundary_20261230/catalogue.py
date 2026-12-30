"""Request only hydrologic features touching the Woodland window."""

import json
import sys
from pathlib import Path
from urllib.parse import urlencode
from urllib.request import Request, urlopen

from fetch import digest

BBOX = "-121.664,38.667,-121.625,38.688"
NHD = "https://hydro.nationalmap.gov/arcgis/rest/services/nhd/MapServer"
NWI = "https://fwspublicservices.wim.usgs.gov/wetlandsmapservice/rest/services/Wetlands/MapServer"
NAIP = "https://planetarycomputer.microsoft.com/api/stac/v1/search?"
CATALOG = {
    "nhd": NHD + "?f=json",
    "nwi": NWI + "?f=json",
    "photos": NAIP
    + urlencode(
        {
            "collections": "naip",
            "bbox": BBOX,
            "datetime": "2009-06-01T00:00:00Z/2010-10-31T23:59:59Z",
            "limit": 60,
        }
    ),
}


def fetch(base, urls):
    assert base.is_dir() and not base.resolve().is_relative_to(
        Path(__file__).resolve().parents[3]
    )
    for label, url in urls.items():
        p = base / (label + ".json")
        try:
            if not p.exists():
                with urlopen(
                    Request(
                        url,
                        headers={
                            "User-Agent": "Bay floodway research https://tripofisch.com/sturgeon/"
                        },
                    ),
                    timeout=15,
                ) as a:
                    b = a.read(8000000)
                obj = json.loads(b)
                assert (
                    len(b) < 8000000
                    and "error" not in obj
                    and not obj.get("exceededTransferLimit")
                    and not obj.get("properties", {}).get("exceededTransferLimit")
                )
                with p.open("xb") as f:
                    f.write(b)
            x = json.loads(p.read_bytes())
            print(
                label,
                digest(p)[:10],
                [(a["id"], a["name"]) for a in x.get("layers", [])],
                len(x.get("features", [])),
                flush=True,
            )
            if x.get("features"):
                for a in x["features"][:2]:
                    print(
                        a.get("id"),
                        str(a.get("properties"))[:300],
                        list(a.get("assets", {})),
                        flush=True,
                    )
                if label == "photos":
                    print(x["features"][0]["assets"]["image"]["href"])
        except (OSError, ValueError, KeyError, AssertionError) as e:
            print(type(e).__name__, str(e)[:80], flush=True)


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Enable assertions")
    fetch(Path(sys.argv[1]), CATALOG)
