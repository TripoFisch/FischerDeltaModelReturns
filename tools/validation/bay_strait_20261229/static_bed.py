"""Retrieve one static NOAA bathymetric subset. Full source citation in the study."""

import json
import os
from pathlib import Path
from urllib.parse import urlencode
from urllib.request import Request, urlopen

from collect_strait import sha

ST = Path(os.environ["ST"])
ENDPOINT = "https://www.ngdc.noaa.gov/thredds/ncss/grid/regional/central_california_1_navd88_2010.nc"
QUERY = {
    "var": "Band1",
    "north": 38.22,
    "south": 37.72,
    "east": -121.86,
    "west": -122.56,
    "horizStride": 1,
    "accept": "netcdf3",
}


def fetch():
    path = ST / "bed2010.nc"
    url = ENDPOINT + "?" + urlencode(QUERY)
    if not path.exists():
        with urlopen(
            Request(url, headers={"User-Agent": "Sturgeon 2.1.3 geometry study"}),
            timeout=140,
        ) as r:
            b = r.read(25_000_001)
            assert len(b) <= 25_000_000 and b[:3] == b"CDF", b[:100]
        path.write_bytes(b)
        Path("bed-source.json").write_text(
            json.dumps({"url": url, "length": len(b), "sha256": sha(b)}, indent=1)
            + "\n"
        )
    record = json.loads(Path("bed-source.json").read_bytes())
    assert record["url"] == url and sha(path.read_bytes()) == record["sha256"]
    print(record)


if __name__ == "__main__":
    fetch()
