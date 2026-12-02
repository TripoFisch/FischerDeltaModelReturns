"""NOAA's Operational Forecast Systems at their stations: the water level each
model writes at its own list of points, every 6 minutes. A national adapter.

Each cycle of an OFS writes two station files beside its fields, in the same
open bucket (ref:noaa_ofs):

    <ofs>/netcdf/YYYY/MM/DD/<ofs>.tHHz.YYYYMMDD.stations.<nowcast|forecast>.nc

The nowcast holds the 6 hours up to the cycle, the forecast the hours after
it. For SSCOFS (ref:noaa_sscofs; checked 30 Nov 2026) the nowcast file is
4,240,499 bytes with 320 stations at 61 times, 360 s apart; the forecast,
49,352,507 bytes. A nowcast file is fetched whole, in one request, and read
in memory: as byte ranges through h5py its many small reads cost a request
each (about 1.1 s apiece from the developer's PC on 1 Dec 2026, against 10 s for
the whole file), and CO-OPS's OPeNDAP copy timed out (504 after 61 s) the
same day.

A station is the store's site `<ofs>:<name>`, the model's own short name
(`sscofs:asto`, as the file names it); the level is stored as
`water_level`, in metres, from the nowcasts only (the model's best account of
the past; a forecast is replaced every cycle). The file names the level
"sea_surface_height_above_geoid" and gives no datum: it is stored as the
model gives it, with no offset, and a check against measured levels takes
each series' own mean off (fdmr_runner.network_run station_checks).
"""

from __future__ import annotations

import io
import urllib.error
from datetime import datetime, timezone

import numpy as np

from fdmr_store import Store, Value

from . import noaa_ofs

SOURCE = "noaa-ofs-stations"
QUANTITY = "water_level"
NOWCAST_S = 6 * 3600  # a cycle's nowcast reaches back 6 hours (ref:noaa_sscofs)


def stations_url(ofs: str, cycle: int, kind: str = "nowcast") -> str:
    """The URL of one cycle's station file (cycle time in s since 1970 UTC;
    kind "nowcast" or "forecast")."""
    d = datetime.fromtimestamp(cycle, timezone.utc)
    return f"{noaa_ofs.BASE}/{ofs}/netcdf/{d:%Y/%m/%d}/{ofs}.t{d:%H}z.{d:%Y%m%d}.stations.{kind}.nc"


def epoch_of(units: str) -> tuple[float, float]:
    """(seconds per unit, the epoch in s since 1970 UTC) from a CF time unit
    such as "seconds since 2018-01-01 00:00:00"."""
    unit, sep, ref = units.partition(" since ")
    per = {"seconds": 1.0, "minutes": 60.0, "hours": 3600.0, "days": 86_400.0}.get(unit.strip())
    if not sep or per is None:
        raise ValueError(f"time units {units!r}")
    ref = ref.strip().replace("T", " ").rstrip("Z").split(".")[0]
    fmt = "%Y-%m-%d %H:%M:%S" if ref.count(":") == 2 else "%Y-%m-%d %H:%M" if ":" in ref else "%Y-%m-%d"
    return per, datetime.strptime(ref, fmt).replace(tzinfo=timezone.utc).timestamp()


def get(url: str) -> bytes:
    """A whole file; FileNotFoundError when it is not there (yet)."""
    try:
        with noaa_ofs._request(url) as r:
            return r.read()
    except urllib.error.HTTPError as e:
        if e.code in (403, 404):
            raise FileNotFoundError(url) from e
        raise


def read(url: str, names: list[str], get=get) -> tuple[np.ndarray, dict[str, np.ndarray]]:
    """The times (s since 1970 UTC) and each named station's level from one
    station file; a name the file does not hold raises. FileNotFoundError when
    the file is not there (yet)."""
    import h5py

    with h5py.File(io.BytesIO(get(url)), "r") as f:
        units = f["time"].attrs["units"]
        per, epoch = epoch_of(units.decode() if isinstance(units, bytes) else str(units))
        t = f["time"][:] * per + epoch
        have = [b"".join(r).decode("ascii", "replace").strip() for r in f["name_station"][:]]
        idx = {}
        for n in names:
            if n not in have:
                raise KeyError(f"{url}: no station {n!r}")
            idx[n] = have.index(n)
        z = f["zeta"]
        cols = sorted(set(idx.values()))
        lo, hi = cols[0], cols[-1] + 1  # one slab across the wanted stations, all times
        block = z[:, lo:hi]
    return np.round(t).astype(np.int64), {n: np.asarray(block[:, i - lo], dtype=float) for n, i in idx.items()}


def cycles_between(start: int, end: int, hours: list[int]) -> list[int]:
    """The cycle times (at `hours` UTC each day) whose nowcasts cover part of
    [start, end]: each cycle at or after `start` whose 6 hours before it begin
    before `end`."""
    day = start - start % 86_400
    out = []
    while day < end + NOWCAST_S:
        for h in sorted(hours):
            c = day + h * 3600
            if c >= start and c - NOWCAST_S < end:
                out.append(c)
        day += 86_400
    return out


class OfsStationsAdapter:
    def __init__(self, store: Store, read=read) -> None:
        self.store, self.read = store, read

    def fetch(self, ofs: str, names: list[str], hours: list[int], start: int, end: int) -> int:
        """Store each named station's nowcast levels for the cycles (at
        `hours` UTC) whose nowcasts cover [start, end]; returns how many
        readings. A cycle not yet posted, or missing from the archive, is
        passed over (it is not there to fetch)."""
        n = missing = 0
        for c in cycles_between(start, end, hours):
            try:
                t, levels = self.read(stations_url(ofs, c), names)
            except FileNotFoundError:
                missing += 1
                continue
            for name, z in levels.items():
                vals = [Value(int(ti), float(zi), None) for ti, zi in zip(t, z) if np.isfinite(zi) and abs(zi) < 1e3]
                if vals:
                    n += self.store.put_values(SOURCE, f"{ofs}:{name}", QUANTITY, "m", vals)
        if missing:
            print(f"{ofs} stations: {missing} cycle(s) not posted", flush=True)
        return n
