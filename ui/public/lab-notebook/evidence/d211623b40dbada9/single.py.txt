"""Explicit, individual global GFS runs. Keep sources outside version control."""

import json
import time
from urllib.parse import urlencode
from datetime import timedelta
from availability import HERE, ISSUES, cycle, stamp, point, fetch

SERVICE = "https://single-runs-api.open-meteo.com/v1/forecast"
NAMES = {
    "temperature_2m": "air_temperature",
    "dew_point_2m": "dew_point",
    "wind_speed_10m": "wind_speed",
    "cloud_cover": "cloud_cover",
}
UNITS = {
    "temperature_2m": "°C",
    "dew_point_2m": "°C",
    "wind_speed_10m": "m/s",
    "cloud_cover": "%",
}
MODEL = "gfs_global"


def single(origin):
    grid = point()
    run = cycle(origin)
    params = dict(
        run=f"{run:%Y-%m-%dT%H:%M}",
        latitude=grid["lat"],
        longitude=grid["lon"],
        timezone="UTC",
        hourly=",".join(NAMES),
        models=MODEL,
        elevation="nan",
        wind_speed_unit="ms",
        cell_selection="nearest",
        forecast_hours=343,
    )
    url = SERVICE + "?" + urlencode(params)
    raw = fetch(url, f"{run:%Y%m%d%H}-point.json", 65000)
    data = json.loads(raw)
    assert (
        data["utc_offset_seconds"] == 0
        and abs(data["latitude"] - grid["lat"]) < 0.07
        and abs(data["longitude"] - grid["lon"]) < 0.07
    )
    assert all(data["hourly_units"][k] == unit for k, unit in UNITS.items())
    assert data["hourly"]["time"] == [
        f"{run + timedelta(hours=h):%Y-%m-%dT%H:%M}" for h in range(343)
    ]
    return data, url, stamp(raw)


if __name__ == "__main__":
    out = []
    for origin in ISSUES:
        data, url, digest = single(origin)
        report = dict(
            issue=origin.isoformat(),
            cycle=cycle(origin).isoformat(),
            source=url,
            sha256=digest,
            lat=data["latitude"],
            lon=data["longitude"],
            source_units=UNITS,
        )
        out.append(report)
        print(origin, report["lat"], report["lon"], flush=True)
        time.sleep(0.25)
    (HERE / "points.json").write_text(
        json.dumps(out, indent=2, ensure_ascii=False) + "\n"
    )
