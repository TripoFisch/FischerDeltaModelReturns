"""A different open winter with no shape changes."""

import sys
from pathlib import Path
from urllib.parse import urlencode

from catalogue import fetch
from visits import PREFIX


def queries():
    p = urlencode(
        {
            "monitoring_location_id": "USGS-11453000",
            "datetime": "1986-01-01/1986-05-31",
            "limit": 500,
            "f": "json",
        }
    )
    return {
        "early": PREFIX + "channel-measurements/items?" + p,
        "quality": PREFIX + "field-measurements/items?" + p,
    }


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Enable assertions")
    fetch(Path(sys.argv[1]), queries())
