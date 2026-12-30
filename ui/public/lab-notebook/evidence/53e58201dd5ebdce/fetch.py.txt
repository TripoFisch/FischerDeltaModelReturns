"""Download seven fixed archived runs. No station readings or current forecasts."""

import hashlib
import json
import sys
import time
from datetime import datetime, timedelta
from pathlib import Path
from urllib.parse import urlencode
from urllib.request import Request, urlopen

ROOT = Path(__file__).resolve().parents[1]
SIX = ROOT / "delta_sky_runs_20261230"
SEPT = ROOT / "delta_sky_extra_20261230"
DAYS = ("08-19", "09-03", "10-03", "10-18", "11-02", "11-19", "09-18")
API = "https://single-runs-api.open-meteo.com/v1/forecast"
UNITS = {
    "temperature_2m": "°C",
    "dew_point_2m": "°C",
    "wind_speed_10m": "m/s",
    "cloud_cover": "%",
    "wind_direction_10m": "°",
}


def load(p):
    return json.loads(p.read_bytes())


def stamp(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def locations():
    airports = {s["name"]: (s["lon"], s["lat"]) for s in load(SIX / "sites.json")["stations"]}
    loc = load(ROOT / "delta_spatial_air_20261230/results.json")["receipts"]["09-18"]["weather_sites"]
    assert all(list(v) == loc[k] for k, v in airports.items())
    return {"center": (-121.6032, 38.10515), **airports, "SFXC1": tuple(loc["SFXC1"])}


def request(day):
    assert day in DAYS
    prev = SEPT if day == "09-18" else SIX
    receipt = load(prev / "driver.json")["coverage"][day]
    init = datetime.fromisoformat(receipt["cycle"])
    issue = datetime.fromisoformat(receipt["origin"])
    assert init <= issue - timedelta(hours=6)
    assert datetime.fromisoformat(receipt["last_noaa_receipt"]) < issue
    assert init.strftime("%m-%d") == day and init.year == 2026 and init.utcoffset() == timedelta(0)
    coords = locations()
    opts = {
        "run": init.strftime("%Y-%m-%dT%H:%M"),
        "latitude": ",".join(str(x[1]) for x in coords.values()),
        "longitude": ",".join(str(x[0]) for x in coords.values()),
        "timezone": "UTC",
        "hourly": ",".join(UNITS),
        "models": "gfs_global",
        "elevation": ",".join(["nan"] * len(coords)),
        "wind_speed_unit": "ms",
        "cell_selection": "nearest",
        "forecast_hours": 343,
    }
    return init, issue, receipt, API + "?" + urlencode(opts)


def fetch(dest):
    for day in DAYS:
        _, _, _, url = request(day)
        target = dest / (day + "-gfs.json")
        if not target.exists():
            req = Request(
                url, headers={"User-Agent": "Sturgeon Delta research https://tripofisch.com/sturgeon/"}
            )
            with urlopen(req, timeout=22) as r:
                assert r.status == 200
                body = r.read(220000)
            assert len(body) < 220000 and len(json.loads(body)) == 5
            with target.open("xb") as stream:
                stream.write(body)
            time.sleep(0.55)
        print(day, stamp(target), load(target)[0]["hourly_units"], flush=True)


if __name__ == "__main__":
    fetch(Path(sys.argv[1]))
