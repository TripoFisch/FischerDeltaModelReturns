"""The inputs and observations for the 2004 Jones Tract hindcast (#158), from
the agencies' public records, written into the region's data:

- `boundary.csv` (date, path, value, units, source): each day's flow at the
  Delta's boundaries that DWR's input set (ref:dwr2026dsm2input) holds only
  from October 2006, from the gauges the live Delta run reads for the same
  paths (regions/sf-bay-delta/dsm2.toml `live`), which are the gauges DWR's
  Dayflow is built from (ref:dwr_dayflow): USGS daily means (ref:usgs_nwis)
  and CDEC daily pumping and reservoir releases (ref:cdec). Dates are
  Pacific Standard Time, as DSM2's clock.
- `observed.csv` (time, station, quantity, value, unit): hourly means of
  CDEC's stage (ft) and specific conductance (uS/cm) at the stations DWR's
  report of the flood shows (ref:dwr2009jonestract, Figs. 1.8 to 1.12): VIC,
  CLC, ANH, BAC and RRI. CDEC's times are Pacific Standard Time all year. An
  hour's mean needs 3 of its 4 quarter-hours; an hourly reading is kept as
  it is. Stage is CDEC's as published (its datum at each station is the
  station's own; the hindcast scores the change against the no-breach run,
  not the level).

    python tools/validation/hindcasts/prepare_jones2004.py regions/sf-bay-delta/hindcasts/jones-tract-2004

A day missing at the Yolo Bypass near Woodland (11453000) is a day the
bypass did not flow: USGS publishes that gauge only while it flows, and
Dayflow counts the rest as nought. The toe drain at Lisbon (CDEC LIS) began
reporting on 21 January 2004; nought is taken before it.
"""

from __future__ import annotations

import csv
import io
import sys
import urllib.parse
import urllib.request
from collections import defaultdict
from datetime import date, datetime, timedelta
from pathlib import Path

FIRST, LAST = date(2003, 12, 1), date(2004, 7, 31)  # a month before the run's start to past its end

# DSS path (A to E parts, as DWR's input files name them) -> (source, site, what, units)
USGS = {
    "/FILL+CHAN/RSAC155/FLOW//15MIN/": "11447650",  # Sacramento River at Freeport
    "/FILL+CHAN/RSAN112/FLOW//15MIN/": "11303500",  # San Joaquin River near Vernalis
    "/FILL+CHAN/BYOLO040/FLOW//15MIN/": "11453000",  # Yolo Bypass near Woodland
    "/FILL+CHAN/RCSM075/FLOW//15MIN/": "11335000",  # Cosumnes River at Michigan Bar
}
CDEC = {  # path -> (station, sensor, duration)
    "/FILL+CHAN/RMKL070/FLOW//15MIN/": ("CMN", 23, "D"),  # Mokelumne: Camanche's release
    "/FILL+CHAN/RCAL009/FLOW//15MIN/": ("NHG", 23, "D"),  # Calaveras: New Hogan's release
    "/FILL+CHAN/CHSWP003/FLOW-EXPORT//15MIN/": ("HRO", 70, "D"),  # Banks pumping
    "/FILL+CHAN/CHDMC004/FLOW-EXPORT//15MIN/": ("TRP", 70, "D"),  # Jones (Tracy) pumping
    "/FILL+CHAN/YOLO_TOEDRAIN/FLOW//15MIN/": ("LIS", 20, "H"),  # Yolo Bypass toe drain at Lisbon
}
ZERO_WHEN_MISSING = {"/FILL+CHAN/BYOLO040/FLOW//15MIN/", "/FILL+CHAN/YOLO_TOEDRAIN/FLOW//15MIN/"}
OBSERVED = [  # (station, sensor, quantity, durations to try, finest first)
    ("VIC", 100, "ec", ("E", "H")), ("CLC", 100, "ec", ("E", "H")),
    ("ANH", 1, "stage", ("E", "H")), ("BAC", 1, "stage", ("E", "H")), ("BAC", 100, "ec", ("E", "H")),
    ("RRI", 1, "stage", ("E", "H")), ("RRI", 100, "ec", ("E", "H")),
]
OBS_FIRST, OBS_LAST = date(2004, 5, 15), date(2004, 7, 31)


def get(url: str) -> str:
    with urllib.request.urlopen(url, timeout=120) as r:
        return r.read().decode("utf-8", errors="replace")


def cdec(station: str, sensor: int, dur: str, lo: date, hi: date) -> list[tuple[datetime, float]]:
    q = urllib.parse.urlencode({"Stations": station, "SensorNums": sensor, "dur_code": dur,
                                "Start": lo.isoformat(), "End": hi.isoformat()})
    out = []
    for r in csv.DictReader(io.StringIO(get(f"https://cdec.water.ca.gov/dynamicapp/req/CSVDataServlet?{q}"))):
        try:
            out.append((datetime.strptime(r["DATE TIME"], "%Y%m%d %H%M"), float(r["VALUE"])))
        except (KeyError, ValueError):
            continue
    return out


def usgs_daily(sites: list[str], lo: date, hi: date) -> dict[str, dict[date, float]]:
    q = urllib.parse.urlencode({"format": "rdb", "sites": ",".join(sites), "parameterCd": "00060",
                                "startDT": lo.isoformat(), "endDT": hi.isoformat()})
    out: dict[str, dict[date, float]] = defaultdict(dict)
    lines = [x for x in get(f"https://waterservices.usgs.gov/nwis/dv/?{q}").splitlines() if x and not x.startswith("#")]
    head = None
    for line in lines:
        f = line.split("\t")
        if f[0] == "agency_cd":
            head = f
            continue
        if head is None or f[0] != "USGS":
            continue
        col = next(i for i, h in enumerate(head) if h.endswith("_00060_00003"))
        try:
            out[f[1]][date.fromisoformat(f[2])] = float(f[col])
        except ValueError:
            continue
    return out


def daily(points: list[tuple[datetime, float]]) -> dict[date, float]:
    s: dict[date, list[float]] = defaultdict(list)
    for t, v in points:
        s[t.date()].append(v)
    return {d: sum(v) / len(v) for d, v in s.items()}


def hourly(points: list[tuple[datetime, float]], event: bool) -> dict[datetime, float]:
    """Each hour's mean, stamped at the hour's start; an event hour needs 3 readings."""
    s: dict[datetime, list[float]] = defaultdict(list)
    for t, v in points:
        s[t.replace(minute=0)].append(v)
    return {h: sum(v) / len(v) for h, v in s.items() if not event or len(v) >= 3}


def main(argv: list[str]) -> int:
    out = Path(argv[0])
    out.mkdir(parents=True, exist_ok=True)
    days = [FIRST + timedelta(days=i) for i in range((LAST - FIRST).days + 1)]
    rows = []
    dv = usgs_daily(list(USGS.values()), FIRST, LAST)
    for path, site in USGS.items():
        for d in days:
            v = dv.get(site, {}).get(d)
            if v is None and path in ZERO_WHEN_MISSING:
                v = 0.0
            if v is not None:
                rows.append((d.isoformat(), path, round(v, 1), "CFS", f"usgs {site}"))
    for path, (st, sensor, dur) in CDEC.items():
        got = daily(cdec(st, sensor, dur, FIRST, LAST))
        for d in days:
            v = got.get(d)
            if v is None and path in ZERO_WHEN_MISSING:
                v = 0.0
            if v is not None:
                rows.append((d.isoformat(), path, round(v, 1), "CFS", f"cdec {st} {sensor} {dur}"))
    with open(out / "boundary.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["date", "path", "value", "units", "source"])
        w.writerows(rows)
    have = defaultdict(int)
    for r in rows:
        have[r[1]] += 1
    for p in [*USGS, *CDEC]:
        print(f"{p}: {have[p]} of {len(days)} days", flush=True)
    obs = []
    for st, sensor, qty, durs in OBSERVED:
        for dur in durs:
            pts = cdec(st, sensor, dur, OBS_FIRST, OBS_LAST)
            if pts:
                h = hourly(pts, dur == "E")
                unit = "ft" if qty == "stage" else "uS/cm"
                obs += [(t.strftime("%Y-%m-%dT%H:%M"), st, qty, round(v, 3), unit) for t, v in sorted(h.items())]
                print(f"{st} {qty}: {len(h)} hours from CDEC ({dur})", flush=True)
                break
        else:
            print(f"{st} {qty}: none on CDEC", flush=True)
    with open(out / "observed.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["time", "station", "quantity", "value", "unit"])
        w.writerows(obs)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
