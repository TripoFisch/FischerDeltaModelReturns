"""Retrieve the two 15-minute Cache Creek discharge series. Keep the raw files private."""
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import sys
import time
from urllib.error import HTTPError
from urllib.parse import urlencode
from urllib.request import urlopen

SITES = ("11451800", "11452500")
ENDPOINT = "https://api.waterdata.usgs.gov/ogcapi/v1/collections/continuous/items"


def fetch(site, year, dest):
    """One UTC water year. Fail if pagination would truncate a 15-minute year."""
    span = f"{year}-10-01T00:00:00Z/{year+1}-09-30T23:59:59Z"
    url = ENDPOINT + "?" + urlencode(dict(f="csv", monitoring_location_id="USGS-"+site,
                                         parameter_code="00060", time=span, limit=40000))
    out = dest/f"{site}-{year}.csv"
    record = out.with_suffix(".json")
    if record.exists():
        receipt = json.loads(record.read_bytes())
        assert receipt["url"] == url
        assert receipt["sha256"] == hashlib.sha256(out.read_bytes()).hexdigest()
        return receipt
    for attempt in range(3):
        try:
            with urlopen(url, timeout=90) as resp:
                assert resp.headers.get_content_type() == "text/csv"
                body = resp.read()
            break
        except (OSError, HTTPError) as exc:
            if attempt == 2 or isinstance(exc, HTTPError) and exc.code < 500:
                raise
            time.sleep((attempt+1)*10)
    n = body.count(b"\n") - 1
    if not 0 < n < 40000:
        raise ValueError("Empty or truncated annual series")
    receipt = dict(site=site, startYear=year, retrieved=datetime.now(timezone.utc).isoformat(),
                   url=url, n=n, sha256=hashlib.sha256(body).hexdigest())
    with out.open("xb") as f:
        f.write(body)
    out.chmod(0o400)
    with record.open("x") as f:
        json.dump(receipt, f, indent=2)
        f.write("\n")
    record.chmod(0o400)
    time.sleep(1)
    return receipt


def main(dest):
    dest.mkdir(exist_ok=True, mode=0o700)
    receipts = []
    for year in range(2015, 2025):
        for site in SITES:
            receipt = fetch(site, year, dest)
            receipts.append(receipt)
            print(site, year, receipt["n"], flush=True)
    with (dest/"requests.json").open("x") as f:
        json.dump(receipts, f, indent=2)
        f.write("\n")


if __name__ == "__main__":
    main(Path(sys.argv[1]))
