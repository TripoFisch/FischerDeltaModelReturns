"""Reacquire only four published NOAA deterministic issued products by digest."""
from pathlib import Path
import hashlib
import json
import time
import sys
from urllib.request import Request, urlopen
from urllib.error import URLError

HERE = Path(__file__).resolve().parent


def fetch(destination):
    known = HERE.parent / "bay_gridley_boundary_20261229" / "issued-2026.json"
    receipts = json.loads(known.read_text())
    destination.mkdir(exist_ok=True)
    for tag in ("20260526", "20260609", "20260701", "20260803"):
        entry = receipts[tag + "-det"]
        url = entry["url"]
        assert url.startswith("https://www.cnrfc.noaa.gov/csv/2026") and url.endswith("_FeatherYuba_csv_export.zip")
        file = destination / (tag + ".zip")
        if file.exists():
            assert hashlib.sha256(file.read_bytes()).hexdigest() == entry["sha256"]
            continue
        try:
            request = Request(url, headers={"User-Agent": "Sturgeon/2.1.6 historical river study"})
            with urlopen(request, timeout=24) as stream:
                data = stream.read(1_000_000)
            assert hashlib.sha256(data).hexdigest() == entry["sha256"]
            file.write_bytes(data)
            print(tag, "verified", len(data), flush=True)
        except (TimeoutError, URLError) as ex:
            print(tag, "availability", str(ex)[:120], flush=True)
        time.sleep(1)


if __name__ == "__main__":
    fetch(Path(sys.argv[1]))
