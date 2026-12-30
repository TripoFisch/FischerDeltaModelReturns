"""Bound the USGS station catalog to the original Woodland site and seasons."""

import sys
from pathlib import Path
from urllib.parse import urlencode

from catalogue import fetch

PREFIX = "https://api.waterdata.usgs.gov/ogcapi/v0/collections/"


def restrictions(year):
    assert year in (1998, 2006, 2011)
    return urlencode(
        {
            "monitoring_location_id": "USGS-11453000",
            "datetime": f"{year}-01-01/{year}-05-31",
            "limit": 500,
            "f": "json",
        }
    )


def endpoints():
    out = {"usgs": PREFIX.rstrip("/") + "?f=json"}
    for year in (1998, 2006, 2011):
        out["visits" + str(year)] = (
            PREFIX + "field-measurements/items?" + restrictions(year)
        )
    for year in (1998, 2006, 2011):
        out["channels" + str(year)] = (
            PREFIX + "channel-measurements/items?" + restrictions(year)
        )
    return out


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Enable assertions")
    fetch(Path(sys.argv[1]), endpoints())
