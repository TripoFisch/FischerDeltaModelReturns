"""The observation side of #184: every fish survey sample's own water
temperature and salinity, as a table of stations and times the model can be
set against.

From the fish importers' tables (tools/validation/fish_history: ltmr.py and
baystudy.py, run first into the same output folder):
- the Bay Study (ref:cdfw_baystudy), from CDFW's own matrices: the midwater
  trawl's surface and column-average readings and the otter trawl's bottom
  readings, at each tow's time;
- the other surveys through LTMRdata (ref:ltmrdata): FMWT, STN, SKT, SLS,
  20-mm, EDSM, DJFMP and Suisun Marsh, surface, and bottom where the survey
  measures it. The export facilities' salvage is left out (its readings are
  the facilities', not a place in the water the model carries).

Only samples with a time (UTC), a position and a reach are kept, and only
readings in a plausible range (temperature 0-35 degC, salinity 0-40 psu).

usage:  python -I observations.py [--out DIR] [--since YYYY-MM-DD]
writes  <out>/survey_wq_obs.csv.gz       one row per reading: survey, sample id, station,
                                         lon, lat, area, reach, time (UTC), position
                                         (surface, bottom, column), temperature, salinity
        <out>/survey_wq_stations.csv     each survey's stations: position, area, reach,
                                         readings, first and last date
"""

from __future__ import annotations

import argparse
import sys
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "fish_history"))
import fish  # noqa: E402

OBS_COLUMNS = ["survey", "sample_id", "station", "lon", "lat", "area", "reach", "time_utc", "position", "temperature_c",
               "salinity_psu"]
STATION_COLUMNS = ["survey", "station", "lon", "lat", "area", "reach", "readings", "first", "last"]
NOT_A_PLACE = {"Salvage"}
TEMP, SAL = (0.0, 35.0), (0.0, 40.0)


def _f(v) -> float | None:
    try:
        x = float(v)
    except (TypeError, ValueError):
        return None
    return x if x == x else None


def _ok(v, lim) -> float | None:
    return v if v is not None and lim[0] <= v <= lim[1] else None


def readings(ltmr: list[dict], bay: list[dict], since: str = "") -> list[dict]:
    out = []

    def add(survey, sid, station, lon, lat, area, reach, t, position, temp, sal):
        temp, sal = _ok(_f(temp), TEMP), _ok(_f(sal), SAL)
        if (temp is None and sal is None) or not t or t[:10] < since or lon in (None, "") or not reach:
            return
        out.append({"survey": survey, "sample_id": sid, "station": station, "lon": float(lon), "lat": float(lat),
                    "area": area, "reach": reach, "time_utc": t, "position": position, "temperature_c": temp,
                    "salinity_psu": sal})

    for r in ltmr:
        if r["survey"] in NOT_A_PLACE or r["survey"] == "Baystudy":  # the Bay Study comes from its own matrices
            continue
        args = (r["survey"], r["sample_id"], r["station"], r["lon"], r["lat"], r["area"], r["reach"], r["time_utc"])
        add(*args, "surface", r["temperature_c"], r["salinity_psu"])
        add(*args, "bottom", r.get("temperature_bottom_c"), r.get("salinity_bottom_psu"))
    for r in bay:
        args = (f"Baystudy_{r['net']}", r["sample_id"], r["station"], r["lon"], r["lat"], r["area"], r["reach"], r["time_utc"])
        add(*args, "surface", r["temperature_c"], r["salinity_psu"])
        add(*args, "column", r.get("temperature_avg_c"), r.get("salinity_avg_psu"))
        add(*args, "bottom", r.get("temperature_bottom_c"), r.get("salinity_bottom_psu"))
    return out


def stations(obs: list[dict]) -> list[dict]:
    by: dict[tuple, dict] = defaultdict(lambda: {"readings": 0, "first": "9999", "last": ""})
    for o in obs:
        s = by[(o["survey"], o["station"])]
        s.update({k: o[k] for k in ("survey", "station", "lon", "lat", "area", "reach")})
        s["readings"] += 1
        s["first"], s["last"] = min(s["first"], o["time_utc"][:10]), max(s["last"], o["time_utc"][:10])
    return sorted(by.values(), key=lambda s: (s["survey"], str(s["station"])))


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--out")
    ap.add_argument("--since", default="", help="keep readings from this UTC date on")
    a = ap.parse_args(argv)
    o = fish.out_dir(a.out)
    ltmr = fish.read_csv(o / "ltmr_samples.csv.gz") if (o / "ltmr_samples.csv.gz").exists() else []
    bay = fish.read_csv(o / "baystudy_tows.csv.gz") if (o / "baystudy_tows.csv.gz").exists() else []
    if not ltmr and not bay:
        raise SystemExit(f"no survey tables in {o}: run fish_history/ltmr.py and baystudy.py first")
    obs = readings(ltmr, bay, a.since)
    n = fish.write_csv(o / "survey_wq_obs.csv.gz", obs, OBS_COLUMNS)
    st = stations(obs)
    fish.write_csv(o / "survey_wq_stations.csv", st, STATION_COLUMNS)
    days = sorted(x["time_utc"] for x in obs)
    print(f"wrote {o / 'survey_wq_obs.csv.gz'}: {n} readings at {len(st)} stations, {days[0][:10] if days else ''} to {days[-1][:10] if days else ''}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
