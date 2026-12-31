"""California Data Exchange Center (CDEC, California Department of Water
Resources). A regional adapter: California stations only (specification 6).

Fetches sensor readings from CDEC's JSON service, converts them to SI units and
UTC, screens out readings no river could produce, and writes them to the store.

- Times: CDEC labels readings in Pacific Standard Time all year, with no
  summer shift. Checked 25 Nov 2026 against the USGS gauge at Bend Bridge in
  July, when the two would differ: flows line up at UTC = CDEC + 8 h.
- Screening: a reading outside the sensor's plausible range (a dropout reads
  0 °F) or a lone spike far from both its neighbours is dropped.

References: ref:cdec (references.toml).
"""

from __future__ import annotations

import logging
from calendar import timegm
from collections import defaultdict
from collections.abc import Iterator, Sequence
from dataclasses import dataclass
from datetime import UTC, datetime
from threading import Lock
from time import monotonic, sleep, strptime
from urllib.parse import urlencode

from fdmr_store import Store, Value

from .http import BACKOFF_S, HttpJsonClient, JsonClient
from .units import AF, CFS, FT, MPH, PLAUSIBLE, PST

BASE = "https://cdec.water.ca.gov/dynamicapp/req/JSONDataServlet"
SOURCE = "cdec"
CHUNK_DAYS = 90  # one request per 90 days keeps each answer small
_REPORTING_STEP = {"E": 900, "H": 3600, "D": 86400}
# For each recovered time, hold only observations on adjacent reporting ticks.
_Neighbours = dict[int, tuple[Value, ...]]
# None marks an ordinary response. An empty tuple marks a recovery with no
# adjacent stored values, which must still defer to ordinary observations.
_PageRow = tuple[dict, tuple[Value, ...] | None]


@dataclass(frozen=True)
class Sensor:
    number: int
    unit: str  # stored unit
    convert: dict  # CDEC unit -> function to the stored unit
    plausible: tuple[float, float]  # in the stored unit
    max_spike: float  # a reading this far from both neighbours, the same way, is dropped


# CDEC's markers for a reading that is missing or not reported (seen live: -9999,
# and -9997 at the Tuolumne below La Grange, 26 Nov 2026). Flow sensors allow
# negative values (tidal channels run both ways), so the range check alone
# does not catch them.
MISSING = (-9999, -9998, -9997)

SENSORS = {
    "water_temperature": Sensor(
        25, "degC", {"DEG F": lambda f: (f - 32) * 5 / 9, "DEG C": lambda c: c}, (0.5, 35.0), 3.0
    ),
    "specific_conductance": Sensor(100, "uS/cm", {"uS/cm": lambda v: v, "US/CM": lambda v: v}, (1.0, 60_000.0), 500.0),
    # The same, from a sensor near the bed (stations in the salt field have both).
    "specific_conductance_bottom": Sensor(102, "uS/cm", {"uS/cm": lambda v: v, "US/CM": lambda v: v}, (1.0, 60_000.0), 500.0),
    "dissolved_oxygen": Sensor(61, "mg/L", {"MG/L": lambda v: v}, (0.0, 25.0), 5.0),
    # Turbidity: older sensors report NTU, newer ones FNU; the two are not the
    # same measure, so they are kept apart. Real spikes happen (a passing
    # boat, a storm), so only the impossible is screened.
    "turbidity_ntu": Sensor(27, "NTU", {"NTU": lambda v: v}, (0.0, 4_000.0), 4_000.0),
    "turbidity_fnu": Sensor(221, "FNU", {"FNU": lambda v: v}, (0.0, 4_000.0), 4_000.0),
    # Stage as the station reports it, on its own datum: m.
    "gage_height": Sensor(1, "m", {"FEET": lambda f: f * FT}, (-15.0, 60.0), 1.0),
    # Flow in a channel: tidal channels run both ways, so negative is allowed.
    "discharge": Sensor(20, "m3/s", {"CFS": lambda q: q * CFS}, (-30_000.0, 30_000.0), 2_000.0),
    # Pumped out of the system (exports, diversions): m3/s.
    "pumping": Sensor(70, "m3/s", {"CFS": lambda q: q * CFS}, (0.0, 1_000.0), 1_000.0),
    "reservoir_outflow": Sensor(23, "m3/s", {"CFS": lambda q: q * CFS}, (0.0, 20_000.0), 20_000.0),
    # A dam's release to the river as its operator controls it ("discharge,
    # control regulating"), such as the Feather's below Thermalito: m3/s.
    "regulated_release": Sensor(85, "m3/s", {"CFS": lambda q: q * CFS}, (0.0, 20_000.0), 20_000.0),
    # A computed outflow, such as the net Delta outflow index (station DTO): in a
    # dry summer more can be pumped and used than flows in, so it may be negative.
    "net_outflow": Sensor(23, "m3/s", {"CFS": lambda q: q * CFS}, (-2_000.0, 20_000.0), 20_000.0),
    # Water held behind a dam: m3 (CDEC reports acre-feet; 1 acre-foot is 1,233.48 m3).
    "reservoir_storage": Sensor(15, "m3", {"AF": lambda v: v * AF}, (0.0, 1.0e11), 1.0e11),
    "reservoir_inflow": Sensor(76, "m3/s", {"CFS": lambda q: q * CFS}, (-1_000.0, 20_000.0), 20_000.0),
    # Wind at a station's own anemometer height (CDEC does not give it): its
    # speed, and the direction it blows from, degrees from north. Gusts are
    # real and direction wraps round, so only the impossible is screened.
    "wind_speed": Sensor(9, "m/s", {"MPH": lambda v: v * MPH}, PLAUSIBLE["wind_speed"], 60.0),
    "wind_direction": Sensor(10, "deg", {"DEG": lambda v: v}, PLAUSIBLE["wind_direction"], 360.0),
}


def to_utc(date: str) -> int:
    """A CDEC time such as "2026-7-9 23:15" (Pacific Standard Time) as seconds since 1970 UTC."""
    return timegm(strptime(date.strip(), "%Y-%m-%d %H:%M")) + PST


def day(t: int) -> str:
    """The calendar day (CDEC's own time) holding t, as CDEC's Start and End take it."""
    return datetime.fromtimestamp(t - PST, UTC).strftime("%Y-%m-%d")


def end_day(t: int) -> str:
    """CDEC's End for readings up to t. CDEC stops at the first moment of the End
    day (checked 25 Nov 2026: End=2026-11-25 gave that day's 00:00 reading and
    nothing after; End=2026-11-26 gave every reading of the 25th), so End is
    the day after the one holding t; readings past t are dropped by the caller."""
    return day(t + 86_400)


def screen(values: Sequence[Value], low: float, high: float, max_spike: float, *,
           neighbours: _Neighbours | None = None) -> list[Value]:
    """Drop readings outside [low, high], then lone spikes: a reading more than
    `max_spike` above both neighbours, or below both. On a recovery, adjacent
    stored readings are evidence only. They never enter the returned rows."""
    ok = [v for v in values if v.value is not None and low <= v.value <= high]
    out = []
    for i, v in enumerate(ok):
        left = ok[i - 1] if i else None
        right = ok[i + 1] if i + 1 < len(ok) else None
        if neighbours:
            for held in neighbours.get(v.t, ()):
                if held.value is None or not low <= held.value <= high:
                    continue
                # Prefer a closer or equally timed reading from an ordinary
                # page, which may contain a legitimate revision.
                if held.t < v.t and (left is None or left.t < held.t):
                    left = held
                if held.t > v.t and (right is None or right.t > held.t):
                    right = held
        if left is not None and right is not None:
            a, b = v.value - left.value, v.value - right.value
            if (a > max_spike and b > max_spike) or (a < -max_spike and b < -max_spike):
                continue
        out.append(v)
    return out


class _Series:
    """Screen a station and sensor once, after merging overlapping calendar days."""

    def __init__(self) -> None:
        self.values: dict[int, Value] = {}
        self.recovered: _Neighbours = {}

    def add(self, value: Value, adjacent: tuple[Value, ...] | None) -> None:
        t = value.t
        if adjacent is None:
            self.recovered.pop(t, None)
        else:
            if t in self.values and t not in self.recovered:
                return  # An ordinary page already supplied this time.
            self.recovered[t] = adjacent
        self.values[t] = value

    def screened(self, sensor: Sensor) -> list[Value]:
        ordered = [self.values[t] for t in sorted(self.values)]
        return screen(ordered, *sensor.plausible, sensor.max_spike, neighbours=self.recovered)


# A successful CDEC request can temporarily return [] even for known data.
# Limit extra traffic across stations, threads and adapter instances in this process.
_log = logging.getLogger(__name__)
_probe_lock = Lock()
_next_empty_probe = 0.0


def _reserve_empty_probe() -> bool:
    global _next_empty_probe
    with _probe_lock:
        now = monotonic()
        if now < _next_empty_probe:
            return False
        _next_empty_probe = now + 120.0
        return True


class CdecAdapter:
    def __init__(self, store: Store, client: JsonClient | None = None) -> None:
        self.store = store
        self.client = client or HttpJsonClient()

    def _has_recoverable_gap(self, stations: Sequence[str], parameters: Sequence[str], duration: str, start: int, end: int) -> bool:
        """The store has no duration column. Require consecutive readings on this clock."""
        step = _REPORTING_STEP.get(duration)
        if step is None or end - start <= step:
            return False
        for site in stations:
            for name in parameters:
                last = self.store.last_value(SOURCE, site, name, start, end)
                if last is None or (last.t - PST) % step:
                    continue
                prior = self.store.last_value(SOURCE, site, name, start, last.t)
                if not prior or prior.t != last.t - step or self.store.unit(SOURCE, site, name) != SENSORS[name].unit:
                    continue
                # A delayed station normally has a gap at the end. Only scan
                # historical stamps when the last expected tick is present.
                if last.t + step < end:
                    return True
                first = start + (PST - start) % step
                present = {v.t for v in self.store.values(SOURCE, site, name, start, end, present=True)}
                if any(t not in present for t in range(first, end, step)):
                    return True
        return False

    def _probe(self, url: str, stations: Sequence[str], by_number: dict[int, str],
               duration: str, start: int, end: int) -> Iterator[_PageRow]:
        """Try once after a suspicious empty page. Only fill genuinely unoccupied times."""
        sleep(BACKOFF_S)
        client = self.client
        if type(client) is HttpJsonClient:
            # Do not multiply the ordinary HTTP retry budget on this optional probe.
            client = HttpJsonClient(timeout_s=min(15.0, client.timeout_s), retries=0, headers=client.headers)
        try:
            recovery = client.get_json(url)
        except (OSError, RuntimeError, ValueError) as exc:
            _log.warning("CDEC empty-response check failed (%s). Keeping existing data.", type(exc).__name__)
            return
        if not isinstance(recovery, list) or not recovery:
            _log.warning("CDEC returned no usable page over previously observed times.")
            return
        step = _REPORTING_STEP[duration]  # _has_recoverable_gap established the clock
        known: dict[tuple[str, str], dict[int, Value]] = {}
        for row in recovery:
            if not isinstance(row, dict) or not row.get("date"):
                continue
            station, name = row.get("stationId"), by_number.get(row.get("SENSOR_NUM"))
            if station not in stations or name is None or row.get("durCode") != duration:
                continue
            stamp = to_utc(row["date"])
            if not start <= stamp < end:
                continue
            key = (station, name)
            if key not in known:
                known[key] = {v.t: v for v in self.store.values(SOURCE, station, name, start, end, present=True)}
            held = known[key]
            if stamp in held:
                continue
            # The store has no duration column. Do not use a distant or
            # off-clock reading to manufacture the other side of a spike.
            adjacent = ()
            if (stamp - PST) % step == 0:
                adjacent = tuple(held[t] for t in (stamp - step, stamp + step) if t in held)
            yield row, adjacent

    def _pages(self, stations: Sequence[str], by_number: dict[int, str], start: int,
               end: int, duration: str) -> Iterator[_PageRow]:
        parameters = tuple(by_number.values())
        probed = False
        t = start
        while t < end:
            t1 = min(end, t + CHUNK_DAYS * 86_400)
            q = urlencode({"Stations": ",".join(stations), "SensorNums": ",".join(str(n) for n in by_number),
                           "dur_code": duration, "Start": day(t), "End": end_day(t1)}, safe=",")
            url = f"{BASE}?{q}"
            rows = self.client.get_json(url)
            if (rows == [] and not probed and monotonic() >= _next_empty_probe
                    and self._has_recoverable_gap(stations, parameters, duration, t, t1) and _reserve_empty_probe()):
                probed = True
                yield from self._probe(url, stations, by_number, duration, t, t1)
            else:
                for row in rows or ():
                    yield row, None
            t = t1

    def _save(self, station: str, parameter: str, unit: str, values: list[Value]) -> int:
        """Overlapping CDEC downloads must not redate an unchanged observation.

        An empty series still records its unit. Keep any batch with a provider
        flag on the original tagged path, including qualifier-specific clocks.
        """
        if not values or any(v.qualifier is not None for v in values):
            return self.store.put_values(SOURCE, station, parameter, unit, values)
        return self.store.put_rolling(SOURCE, station, {parameter: (unit, values)})

    def fetch_values(self, station: str, parameter: str, start: int, end: int, duration: str = "H") -> int:
        """Fetch one sensor at one station for [start, end) (s since 1970), store it,
        and return how many readings were kept."""
        sensor = SENSORS[parameter]
        series = _Series()
        for r, adjacent in self._pages((station,), {sensor.number: parameter}, start, end, duration):
            v, unit = r.get("value"), (r.get("units") or "").strip()
            if v is None or v in MISSING:
                continue
            if unit not in sensor.convert:
                raise ValueError(f"CDEC {station} sensor {sensor.number}: unexpected unit {unit!r}")
            ts = to_utc(r["date"])
            if start <= ts < end:
                value = Value(ts, float(sensor.convert[unit](v)), (r.get("dataFlag") or "").strip() or None)
                series.add(value, adjacent)
        return self._save(station, parameter, sensor.unit, series.screened(sensor))

    def fetch_many(self, stations: Sequence[str], parameters: Sequence[str], start: int, end: int, duration: str = "H") -> dict[tuple[str, str], int]:
        """Several sensors at several stations for [start, end), in one request
        per chunk of days plus at most one empty-response check. CDEC answers
        for every station and sensor asked at once. Stores each series as `fetch_values` does; returns how many
        readings were kept per (station, parameter). A sensor a station lacks
        is simply absent.

        CDEC's rows name only the sensor number, and two parameters may share
        one (reservoir_outflow and net_outflow are both 23, with different
        plausible ranges), so a request asks each number for one parameter
        only: one that would ask a number twice is refused (#102)."""
        wanted = [(SENSORS[p].number, p) for p in parameters]
        numbers = [n for n, _ in wanted]
        twice = sorted(p for n, p in wanted if numbers.count(n) > 1)
        if twice:
            raise ValueError(f"CDEC: one sensor number asked for more than one parameter in one request: {', '.join(twice)}")
        by_number = dict(wanted)
        raw: defaultdict[tuple[str, str], _Series] = defaultdict(_Series)
        for r, adjacent in self._pages(stations, by_number, start, end, duration):
            p = by_number.get(r.get("SENSOR_NUM"))
            v, unit = r.get("value"), (r.get("units") or "").strip()
            if p is None or v is None or v in MISSING:
                continue
            sensor = SENSORS[p]
            if unit not in sensor.convert:
                raise ValueError(f"CDEC {r.get('stationId')} sensor {sensor.number}: unexpected unit {unit!r}")
            ts = to_utc(r["date"])
            if start <= ts < end:
                key = (str(r.get("stationId")), p)
                value = Value(ts, float(sensor.convert[unit](v)), (r.get("dataFlag") or "").strip() or None)
                raw[key].add(value, adjacent)
        out = {}
        for (st, p), series in raw.items():
            sensor = SENSORS[p]
            out[(st, p)] = self._save(st, p, sensor.unit, series.screened(sensor))
        return out
