"""Collect the independent season blocks and the gauge metadata from the public services."""

import json
import subprocess
import sys
import time
from datetime import date, timedelta
from pathlib import Path
from urllib.parse import urlencode

RIVERS = ("07381490", "07381590", "07381600")
SEA = "8764227"
USGS = "https://api.waterdata.usgs.gov/ogcapi/v0/collections/"
NOAA = "https://api.tidesandcurrents.noaa.gov/api/prod/datagetter"
BLOCKS = [date(y, m, 5) for y in (2024, 2025, 2026) for m in (1, 4, 7, 10)]


def urls():
    for sid in RIVERS:
        yield f"meta-{sid}", USGS + f"monitoring-locations/items/USGS-{sid}?f=json"
    for start in BLOCKS:
        end = start + timedelta(days=22)
        for sid in RIVERS:
            query = dict(
                monitoring_location_id="USGS-" + sid,
                parameter_code="00060",
                time=f"{start}T00:00:00Z/{end}T00:00:00Z",
                limit=10000,
                f="json",
            )
            yield f"{start}-{sid}", USGS + "continuous/items?" + urlencode(query)
            if sid != RIVERS[0]:
                query["parameter_code"] = "00065"
                yield (
                    f"level-{start}-{sid}",
                    USGS + "continuous/items?" + urlencode(query),
                )
        query = dict(
            product="water_level",
            station=SEA,
            begin_date=start.strftime("%Y%m%d"),
            end_date=end.strftime("%Y%m%d"),
            time_zone="gmt",
            units="metric",
            datum="MSL",
            format="json",
            application="Sturgeon",
        )
        yield f"{start}-{SEA}", NOAA + "?" + urlencode(query)


def download(folder, name, url):
    file = folder / (name + ".json")
    if file.exists():
        return
    result = subprocess.run(
        ["curl", "-fsSL", "--compressed", "--max-time", "55", "--retry", "1", url],
        capture_output=True,
    )
    if result.returncode:
        print(name, result.returncode, result.stderr[-143:], flush=True)
        return
    obj = json.loads(result.stdout)
    if not (obj.get("features") or obj.get("data") or obj.get("properties")):
        print(name, "empty", result.stdout[:120], flush=True)
        return
    if any(link.get("rel") == "next" for link in obj.get("links", [])):
        raise ValueError("response truncated: " + name)
    file.write_bytes(result.stdout)
    print(name, len(obj.get("features", obj.get("data", []))), flush=True)
    time.sleep(1)


if __name__ == "__main__":
    Path(sys.argv[1]).mkdir(parents=True, exist_ok=True)
    for name, url in urls():
        if len(sys.argv) == 2 or name.startswith(tuple(sys.argv[2:])):
            folder = Path(sys.argv[1])
            download(folder, name, url)
            if not (folder / (name + ".json")).is_file():
                raise RuntimeError("No usable response for " + name)
