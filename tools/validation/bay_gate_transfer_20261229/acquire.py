"""Small public data requests, one per resource. Run on a fresh study copy."""
import hashlib
import json
import time
from datetime import UTC, datetime
from pathlib import Path
from urllib.parse import urlencode
from urllib.request import Request, urlopen
from urllib.error import HTTPError

USGS = "https://api.waterdata.usgs.gov/ogcapi/v0/collections/continuous/items?"
WDL = ("https://data.cnra.ca.gov/dataset/fcba3a88-a359-4a71-a58c-6b0ff8fdc53f/"
       "resource/cdb5dd35-c344-4969-8ab2-d0e2d6c00821/download/station-trace-download-links.csv")


def digest(data):
    return hashlib.sha256(data).hexdigest()


def query(code):
    return USGS + urlencode(dict(monitoring_location_id="USGS-011058798",
                                 parameter_code=code,
                                 datetime="2017-09-27T00:00:00Z/2017-10-01T12:00:00Z",
                                 limit=5000, f="json"))


def acquire():
    here = Path("raw")
    here.mkdir(exist_ok=True)
    rows = {}
    for name, url in [("00065.json", query("00065")), ("00060.json", query("00060")),
                      ("links.csv", WDL)]:
        path = here / name
        if path.exists():
            raise FileExistsError(name)
        record = rows[name] = dict(url=url, requested=datetime.now(UTC).isoformat())
        try:
            with urlopen(Request(url, headers={"User-Agent": "Sturgeon research gate transfer/1"}),
                         timeout=35) as response:
                record["status"] = response.status
                data = response.read(12_000_001)
                if len(data) > 12_000_000:
                    raise RuntimeError("Resource too large for this trial")
                record.update(sha256=digest(data), size=len(data))
                path.write_bytes(data)
        except HTTPError as exc:
            record["status"] = exc.code
            if exc.code == 429:
                raise
        finally:
            Path("inputs.json").write_text(json.dumps(rows, indent=2) + "\n")
        print(name, record["status"], record.get("size", 0))
        time.sleep(3)


if __name__ == "__main__":
    acquire()
