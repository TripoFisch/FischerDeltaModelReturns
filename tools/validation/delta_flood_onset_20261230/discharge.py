"""Station-specific USGS field measurements. Public development years only."""

import json
import sys
from pathlib import Path
from urllib.parse import urlencode

from catalogue import fetch

URL = "https://api.waterdata.usgs.gov/ogcapi/v0/collections/"
SITE = "USGS-11453000"


def urls():
    params = {
        "monitoring_location_id": SITE,
        "datetime": "2015-01-01/2023-12-31",
        "limit": 500,
        "f": "json",
    }
    records = {"sections": URL + "channel-measurements/items?" + urlencode(params)}
    for name, param in [("flow", "00060"), ("height", "00065")]:
        records[name] = (
            URL
            + "field-measurements/items?"
            + urlencode({**params, "parameter_code": param})
        )
    return records


def rows(root, k):
    assert k in urls()
    record = json.loads((root / (k + ".json")).read_bytes())
    assert not any(x["rel"] == "next" for x in record["links"])
    values = [v["properties"] for v in record["features"]]
    assert all(
        r["monitoring_location_id"] == SITE and "2015-01-01" <= r["time"] < "2024-01-01"
        for r in values
    )
    if k != "sections":
        assert all(
            r["parameter_code"] == ("00060" if k == "flow" else "00065") for r in values
        )
    return values


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Enable assertions")
    root = Path(sys.argv[1])
    fetch(root, urls())
    for k in urls():
        print(k, len(rows(root, k)))
