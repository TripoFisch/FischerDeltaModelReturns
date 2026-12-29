"""Only four historical temperature requests, with the registered time and source limits."""

import sys
from datetime import UTC, datetime, timedelta
from pathlib import Path
from unittest.mock import patch
from urllib.parse import urlencode

from seasonal_inputs import CODE, HERE, PERIODS, SITES, begin, fetch_gates, lock, put

CACHE = HERE / "research"
WINDOW = (
    datetime(2026, 12, 29, 12, 20, tzinfo=UTC),
    datetime(2026, 12, 29, 12, 45, tzinfo=UTC),
)


def address(site, year, code):
    assert site in SITES and code == CODE and year in PERIODS
    a = begin(year)
    b = a + timedelta(days=42)
    dates = a.strftime("%Y-%m-%dT00:00:00Z/") + b.strftime("%Y-%m-%dT00:00:00Z")
    query = {
        "monitoring_location_id": "USGS-" + site,
        "limit": 5000,
        "f": "json",
        "parameter_code": code,
        "datetime": dates,
    }
    return fetch_gates.BASE + "?" + urlencode(query), f"{site}-{year}-{code}.json"


def main():
    assert len(sys.argv) == 2 and sys.argv[1] in ("--live", "--replay")
    live = sys.argv[1] == "--live"
    state = {"identity": lock("water.sha256"), "requests": []}
    assert CACHE.is_dir()
    if live:
        assert not list(CACHE.glob("*.reserve"))
    with patch.multiple(fetch_gates, DEPOT=CACHE, PERMIT=WINDOW, address=address):
        for year in PERIODS:
            for site in SITES:
                if live:
                    assert len(list(CACHE.glob("*.reserve"))) < 4
                fetch_gates.get(state, site, year, CODE, live=live)
    assert len(state["requests"]) == 4
    put(Path("water.json"), state)


if __name__ == "__main__":
    main()
