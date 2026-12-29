"""Provider and launch-hour sensitivity on previously studied windows only."""

import json
import sys
from datetime import datetime
from unittest.mock import patch

import gauges_rain
import numpy as np

from forecast_route import branches, calibration
from route_gauges import CFS, days, launch, observations
from route_inputs import DATES, GAUGES, cdec, loc, rain, rain_dates, read, save


def collect():
    index = {}
    for group, dates in (
        ("dev", ("2024-11-01", "2024-12-10")),
        ("check", ("2022-12-30", "2023-03-07")),
    ):
        index[group] = cdec(GAUGES[:6], "D", *dates, "revision-" + group, 41)
    save("revision-receipt", index)


def report():
    result = {}
    params = calibration()
    for group in ["dev", "check"]:
        output = {}
        daily = {}
        for r in json.loads(loc(read("revision-receipt")[group]).read_bytes()):
            assert r["units"] == "CFS" and r["SENSOR_NUM"] == 41
            if r["value"] is None or r["value"] < 0:
                continue
            key = (
                r["stationId"],
                datetime.strptime(r["date"], "%Y-%m-%d %H:%M").date().isoformat(),
            )
            daily[key] = (r["value"] * CFS, r["dataFlag"])
        observations_h, _ = observations(group)
        means = days(observations_h)
        with patch.object(gauges_rain, "loc", loc):
            usgs, flags, _ = gauges_rain.series(group)
        for j, name in enumerate(GAUGES[:6]):
            pairs = []
            for d in sorted(set(usgs) & set(means)):
                other, flag = daily.get((name, d.isoformat()), (np.nan, None))
                if np.isfinite([means[d][j], usgs[d][j], other]).all():
                    pairs.append(
                        (
                            d.isoformat(),
                            means[d][j],
                            usgs[d][j],
                            other,
                            bool(flags[d][j]),
                            flag,
                        )
                    )
            if not pairs:
                continue
            error = np.array([[x - y, a - y, x - a] for d, x, y, a, _, _ in pairs])
            peak = int(abs(error[:, 0]).argmax())
            largest = pairs[peak]
            complement = np.delete(abs(error[:, 0]), peak)
            output[name] = {
                "n": len(pairs),
                "mae": np.abs(error).mean(0).tolist(),
                "extreme": largest,
                "mae_excluding_worst": complement.mean(),
            }
        sensitivities = {}
        clocks = {}
        for dt in DATES[group]:
            with patch.object(gauges_rain, "loc", loc):
                u, clock = gauges_rain.latest(dt, group)
            h, x, y, ages = launch(dt, observations_h, means)
            clocks[dt] = {
                "delta_cms": (x[:6] - u).tolist(),
                "source": clock,
                "cdec_age_h": ages[:6],
            }
            if dt not in rain_dates(group):
                continue
            (weather, _), _ = rain(dt, group)
            for tag, start in [
                ("live", x[:6]),
                ("usgs", u),
                ("previous", h[-1, :6]),
                ("high", x[:6] * 1.05),
                ("low", x[:6] * 0.95),
            ]:
                q = branches(weather, h[:, :6], start, params, dt)
                for method in ["direct-linear", "growing-tank"]:
                    sensitivities.setdefault(tag + "-" + method, []).extend(
                        (q[method] - y[:, 5]).tolist()
                    )
        values = {k: np.sqrt(np.mean(np.square(v))) for k, v in sensitivities.items()}
        result[group] = {"pairing": output, "clock": clocks, "BND_rmse": values}
        print(group, output["CWA"], {k: round(v, 2) for k, v in values.items()})
    save("revisions", result)


if __name__ == "__main__":
    if sys.argv[1:] == ["collect"]:
        collect()
    else:
        report()
