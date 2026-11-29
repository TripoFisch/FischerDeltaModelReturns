"""Units, times and plausible ranges shared by the adapters (#101).

The US agencies publish in US customary units; the store holds SI. Each
conversion here is exact by definition:

- The international foot is 0.3048 m exactly, by the 1959 agreement of the
  English-speaking national standards laboratories (US National Bureau of
  Standards, "Refinement of values for the yard and the pound", Federal
  Register 24, 5348, 1 July 1959).
- An acre is 43,560 square feet (a chain by a furlong, 66 ft by 660 ft), so
  an acre-foot, an acre one foot deep, is 43,560 cubic feet: 1,233.48 m3.
- A mile is 5,280 feet (8 furlongs), so a mile an hour is 0.44704 m/s.
- Pacific Standard Time is UTC less eight hours, the time of 120 degrees
  west (15 U.S.C. 261). The adapters that read it say which of their
  sources report in it all year, without daylight time.
"""

from __future__ import annotations

from datetime import datetime, timezone

FT = 0.3048  # m in an international foot, exact (1959)
CFS = FT**3  # m3/s in a cubic foot per second
KCFS = 1000 * CFS  # m3/s in a thousand cubic feet per second
AF = 43_560 * FT**3  # m3 in an acre-foot: 43,560 cubic feet
MPH = 5_280 * FT / 3600  # m/s in a mile an hour: a mile is 5,280 feet
PST = 8 * 3600  # s that Pacific Standard Time runs behind UTC

# The range a reading must lie in to be kept, in the store's units: wide
# enough for any real weather or water at a station, narrow enough to drop a
# sensor fault or a missing-value code (999, 9999). FDMR's choice: these
# screen out the impossible, not the unusual, and are not tuned to a place.
PLAUSIBLE: dict[str, tuple[float, float]] = {
    "air_temperature": (-40.0, 55.0),  # degC
    "dew_point": (-50.0, 40.0),  # degC
    "wind_speed": (0.0, 60.0),  # m/s
    "wind_gust": (0.0, 80.0),  # m/s
    "wind_direction": (0.0, 360.0),  # degrees from north, by definition
    "cloud_cover": (0.0, 1.0),  # fraction of the sky, by definition
    "air_pressure": (850.0, 1090.0),  # hPa
    "precipitation": (0.0, 200.0),  # mm in an hour: the US hourly record is about 300 mm, a forecast's far less
    "water_temperature": (-2.0, 40.0),  # degC: sea water freezes near -1.9
    "salinity": (0.0, 42.0),  # psu
    "water_level": (-5.0, 10.0),  # m, on a tide station's datum
    "wave_height": (0.0, 25.0),  # m, significant: past the largest measured at sea
    "wave_period_mean": (0.0, 40.0),  # s
    "wave_period_peak": (0.0, 40.0),  # s
    "wave_direction": (0.0, 360.0),  # degrees from north it comes from, by definition
}


def iso_utc(s: str) -> int:
    """An ISO 8601 date or time ("2026-11-25", "2026-11-25T13:00:00.5Z",
    "2026-11-25 13:00+01:00") as whole seconds since 1970 UTC. A time with a
    zone or offset is read in it; one without is taken as UTC."""
    dt = datetime.fromisoformat(s.strip())
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=timezone.utc)
    return int(dt.timestamp() // 1)
