"""USGS field measurements preceding the later flood screen, no discharge time series."""
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import sys
from urllib.parse import urlencode
from urllib.request import urlopen

from acquire import SITES

BASE = "https://api.waterdata.usgs.gov/ogcapi/v1/collections/channel-measurements/items"


def retrieve(dest):
    dest.mkdir(mode=0o700)
    requests = []
    for site in SITES:
        url = BASE + "?" + urlencode(dict(f="json", monitoring_location_id="USGS-"+site,
                                         time="1990-10-01T00:00:00Z/2020-09-30T23:59:59Z", limit=5000))
        with urlopen(url, timeout=60) as r:
            body = r.read()
        data = json.loads(body)
        if not 0 < len(data["features"]) < 5000 or any(x["rel"] == "next" for x in data["links"]):
            raise ValueError("Incomplete survey data")
        out = dest/f"{site}.json"
        out.write_bytes(body)
        out.chmod(0o400)
        requests.append(dict(site=site, url=url, retrieved=datetime.now(timezone.utc).isoformat(),
                             n=len(data["features"]), sha256=hashlib.sha256(body).hexdigest()))
    (dest/"surveys.json").write_text(json.dumps(requests, indent=2)+"\n")


if __name__ == "__main__":
    retrieve(Path(sys.argv[1]))
