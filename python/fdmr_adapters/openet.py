"""Daily OpenET ensemble estimates of water lost by crops and soil.

One polygon returns mean depth in mm for each UTC day. A credential in
~/.config/fdmr/openet-api-key is required. References: ref:openet and
ref:melton2022openet in references.toml.
"""

from __future__ import annotations

import math
import time
from pathlib import Path

from fdmr_store import Store, Value

from . import http
from .units import iso_utc

SOURCE = "openet"
URL = "https://openet-api.org/raster/timeseries/polygon"
KEY_FILE = Path.home() / ".config" / "fdmr" / "openet-api-key"
DAY = 86_400
PARAMETER = "evapotranspiration"


class NoReadings(ValueError):
    """A valid response without any usable daily measurements."""


def _post(body: dict, key: str) -> list:
    # One metered request per slot. The next poll handles transient failures.
    return http.post_json(URL, body, headers={"Authorization": key}, timeout=300, retries=0)


def outline(area: dict) -> list[float]:
    """An area's box as the flat lon, lat ring OpenET takes."""
    w, s, e, n = area["box"]
    return [w, s, e, s, e, n, w, n, w, s]


def _day(t: int) -> str:
    return time.strftime("%Y-%m-%d", time.gmtime(t))


def _read(rows: list, start: int, end: int) -> dict[int, float]:
    """Validate the whole response before storing any observations."""
    if not isinstance(rows, list):
        raise ValueError("OpenET expected a list of daily records")
    readings: dict[int, float] = {}
    for row in rows:
        if not isinstance(row, dict) or "et" not in row or not isinstance(row.get("time"), str):
            raise ValueError("OpenET missing daily time or ET")
        # Time is a UTC daily label. Only completed requested days are eligible.
        t = iso_utc(row["time"])
        t -= t % DAY
        if not start <= t <= end or row["et"] is None:
            continue
        value = float(row["et"])
        if isinstance(row["et"], bool) or not math.isfinite(value) or value < 0:
            raise ValueError("OpenET invalid daily depth")
        if t in readings and readings[t] != value:
            raise ValueError("OpenET conflicting daily depths")
        readings[t] = value
    return readings


class OpenEtAdapter:
    def __init__(self, store: Store, key: str | None = None, post=_post) -> None:
        self.store = store
        self.key = key if key is not None else KEY_FILE.read_text(encoding="utf-8").strip()
        self.post = post

    def fetch(self, area: dict, start: int, end: int, *, repair_gaps: bool = False) -> int:
        """Fill daily depths over inclusive dates. Return the number newly stored.

        Scheduled refreshes include up to one held week before the first gap. That
        gives a delayed source some known dates to return while the newest days
        are unavailable. Never overwrite those days or change their fetch time.
        """
        site = area["site"]
        start -= start % DAY
        end -= end % DAY
        if start > end:
            return 0
        held = {v.t for v in self.store.values(SOURCE, site, PARAMETER, start, end + DAY, present=True)}
        if repair_gaps:
            # A lagged fallback can consist entirely of held dates. Still ask
            # for the last week so that a continuing outage stays visible.
            missing = next((t for t in range(start, end + DAY, DAY) if t not in held), end + DAY)
            first = max(start, missing - 7 * DAY)
        else:
            first = max(held) + DAY if held else start
            if first > end:
                return 0
        rows = self.post({"date_range": [_day(first), _day(end)], "interval": "daily", "geometry": outline(area),
                          "model": "Ensemble", "variable": "ET", "reference_et": "gridMET", "reducer": "mean",
                          "units": "mm", "file_format": "JSON"}, self.key)
        values = _read(rows, first, end)
        if repair_gaps and not values:
            raise NoReadings("OpenET returned no usable daily records")
        new = [Value(t, depth) for t, depth in values.items() if t not in held]
        return self.store.put_values(SOURCE, site, PARAMETER, "mm", new) if new else 0
