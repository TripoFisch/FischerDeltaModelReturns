"""Validate the published Stage IV accumulation endpoint separately from date time."""
import math
from datetime import UTC, datetime


def stage_clock(data_time, scalar_time, scalar_units, end):
    actual = datetime.strptime(data_time, "%Y%m%dT%H:%M:%S").replace(tzinfo=UTC)
    # NOAA defines the daily accumulation by the indicated date and 12Z
    # endpoint. Revised files often use midnight for the scalar coordinate;
    # the recent Dec3 file instead contains a within-date scalar timestamp.
    # Neither representation is silently interpreted as an accumulation end.
    if (scalar_units != "seconds since 1970-01-01" or not math.isfinite(scalar_time)
            or int(actual.timestamp()) != end or end % 86400 != 43200
            or not end - 43200 <= scalar_time < end + 43200):
        raise ValueError("Stage IV date/accumulation clock mismatch")
    return {"accumulation_end_utc": actual.isoformat(), "netcdf_scalar_time": scalar_time,
            "netcdf_scalar_time_units": scalar_units,
            "scalar_representation": "midnight_date" if scalar_time == end - 43200 else "within_date_timestamp",
            "clock_rule": "Global data_time fixes the 12Z accumulation end; scalar time must be within the same UTC date."}
