"""Fetch a single historical precipitation estimate at the event survey point."""

import sys
from pathlib import Path
from urllib.error import HTTPError
from urllib.request import urlopen

from precip import HERE, digest

URL = "https://daymet.ornl.gov/single-pixel/api/data?lat=38.23&lon=-121.48&vars=prcp&years=1986"

if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Enable assertions")
    out = Path(sys.argv[1]) / "daymet.csv"
    assert not out.resolve().is_relative_to(HERE.parents[2])
    if not out.exists():
        try:
            with urlopen(URL, timeout=16) as response:
                data = response.read(120000)
            assert len(data) < 120000 and b"prcp" in data
            with out.open("xb") as dest:
                dest.write(data)
        except HTTPError as error:
            print("Unavailable", error.code)
            raise SystemExit(1) from None
    print(digest(out), out.stat().st_size, out.read_text()[:500])
