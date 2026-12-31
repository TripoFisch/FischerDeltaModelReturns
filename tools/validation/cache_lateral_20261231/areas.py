"""Retrieve only the two public drainage-area metadata records."""
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import sys
from urllib.request import urlopen

from acquire import SITES
from floods import write

BASE = "https://api.waterdata.usgs.gov/ogcapi/v1/collections/monitoring-locations/items/USGS-"


def areas():
    rows = []
    for s in SITES:
        url = BASE+s+"?f=json"
        with urlopen(url, timeout=30) as f:
            data = f.read()
        p = json.loads(data)["properties"]
        rows.append(dict(site=s, url=url, sha256=hashlib.sha256(data).hexdigest(),
                         fetched=datetime.now(timezone.utc).isoformat(),
                         name=p["monitoring_location_name"], areaMi2=float(p["drainage_area"])))
    if [x["areaMi2"] for x in rows] != [964., 1139.]:
        raise ValueError("Metadata changed since registration")
    return rows


if __name__ == "__main__":
    write(Path(sys.argv[1]), areas())
