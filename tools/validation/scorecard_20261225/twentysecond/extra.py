"""Additional months outside the previous outlet study."""

import sys
from datetime import date, timedelta
from pathlib import Path
from unittest.mock import patch
from urllib.parse import urlencode
import fetch

BLOCKS = [date(year, month, 5) for year in (2025, 2026) for month in (2, 5, 8, 11)]
BLIND = [date(year, month, 5) for year in (2025, 2026) for month in (3, 6, 9)]


def urls():
    with patch.object(fetch, "BLOCKS", BLOCKS + BLIND):
        yield from fetch.urls()
    sid = "07381515"
    yield f"meta-{sid}", fetch.USGS + f"monitoring-locations/items/USGS-{sid}?f=json"
    for day in fetch.BLOCKS + BLOCKS + BLIND:
        end = day + timedelta(days=22)
        query = dict(
            monitoring_location_id="USGS-" + sid,
            parameter_code="00065",
            time=f"{day}T00:00:00Z/{end}T00:00:00Z",
            limit=10000,
            f="json",
        )
        yield f"level-{day}-{sid}", fetch.USGS + "continuous/items?" + urlencode(query)
    for start, end in (("20110520", "20110617"), ("20110618", "20110630")):
        query = dict(
            product="water_level",
            station=fetch.SEA,
            begin_date=start,
            end_date=end,
            time_zone="gmt",
            units="metric",
            datum="MSL",
            format="json",
            application="Sturgeon",
        )
        yield f"{start}-{fetch.SEA}", fetch.NOAA + "?" + urlencode(query)


if __name__ == "__main__":
    folder = Path(sys.argv[1])
    folder.mkdir(parents=True, exist_ok=True)
    for name, url in urls():
        fetch.download(folder, name, url)
