"""Assemble same-issue point forecasts, preserve external forecasts separately."""

import sys

import numpy as np

from adj_rain import corrections, native_daily, uncertainty
from analog_rain import analogs
from archive_rain import DATES, IDS, rain_dates
from gauges_rain import DELTA_INDEX, read, series, snapshot
from issued_rain import native, weather
from junction_rain import coefficients, discharge
from pulse_rain import alternatives, consensus, envelopes, hybrid
from rainfall import fit, physics
from supply import CACHE, save
from training import history


def plan(grid, rain):
    return {
        "runoff": fit(grid, rain),
        "routing": coefficients(grid),
        "high_water": np.quantile(grid[:, DELTA_INDEX], 0.95, axis=0).tolist(),
    }


def make_forecast(grid, rain, parameters, hist, current, rfc, gefs, day):
    forecasts = {}
    intervals = {}
    detail = {}
    for key, value in [("hold", current), ("prior", hist[-1])]:
        forecasts[key] = np.tile(value[DELTA_INDEX], (14, 1))
    if rfc.get("det") is not None:
        forecasts["NOAA-det"] = native_daily(rfc["det"]).mean(2)
    if rfc.get("hefs") is not None:
        runoff = native_daily(rfc["hefs"])
        forecasts["NOAA-mean"] = runoff.mean(2)
        forecasts["NOAA-median"] = np.median(runoff, 2)
        corrected = corrections(rfc["hefs"], current)
        intervals = uncertainty(runoff, corrected["anchor"], current, grid)
        for k, p in corrected.items():
            forecasts["adjust-" + k] = p.mean(2)
        independent = forecasts["NOAA-mean"][:, :3]
        for method in ["sum", "blend", "quiet", "fitted", "max", "carry"]:
            forecasts["route-" + method] = discharge(
                independent, current, parameters["routing"], method
            )
    if gefs is not None:
        gefs, gefs_hourly = gefs
        flows = physics(gefs, grid, hist, current, parameters["runoff"])
        analog, detail = analogs(gefs, grid, rain, hist, current)
        extra, detail["physical"] = alternatives(
            gefs, gefs_hourly, day, parameters["runoff"], grid, hist, current
        )
        for k, v in (flows | analog | extra).items():
            forecasts["rain-" + k] = discharge(v, current, parameters["routing"])
        for k, t in consensus(forecasts).items():
            forecasts["rain-" + k] = discharge(t, current, parameters["routing"])
        forecasts.update(hybrid(forecasts, current, grid))
        intervals.update(envelopes(forecasts, intervals))
    return forecasts, intervals, detail


def arrays(batch, name, shape):
    return np.stack(
        [np.array(b[name]) if name in b else np.full(shape, np.nan) for b in batch]
    )


def replay(group):
    if group != "dev":
        from freeze_rain import verify

        verify()
    grid, rain, _ = history()
    params = plan(grid, rain)
    if group == "dev":
        save("parameters.json", params)
    else:
        assert params == read("parameters")
    record, quality, tally = series(group)
    metadata = {"USGS": tally}
    points, bands, targets, estimates = [], [], [], []
    for d in DATES[group]:
        met = {}
        h, current, truth, flag, info = snapshot(d, group, record, quality)
        met["observation_clock"] = info
        met["targets"] = np.isfinite(truth).sum(0).tolist()
        met["estimated"] = flag.sum(0).tolist()
        rfc = {}
        for k in ("hefs", "det"):
            rfc[k], met[k] = native(d, group, k)
        gefs = None
        if d in rain_dates(group):
            gefs, met["rain"] = weather(d, group)

        assert np.isfinite(h).all() and np.isfinite(current).all()
        p, b, met["analog"] = make_forecast(
            grid, rain, params, h, current, rfc, gefs, d
        )
        # Remove the issue-day mean (contains future hours) and all later gauge
        # readings. Recompute every case and interval from the resulting inputs.
        from archive_rain import iso

        hidden = {day: val for day, val in record.items() if day < iso(d).date()}
        h2, x2, blank, _, _ = snapshot(d, group, hidden, quality)
        assert np.isnan(blank).all()
        p2, b2, _ = make_forecast(grid, rain, params, h2, x2, rfc, gefs, d)
        for key, value in (p | b).items():
            assert np.array_equal(value, (p2 | b2)[key], equal_nan=True)
            assert not np.any(np.array(value) < 0)
        met["unchanged_cases_future_removed"] = len(p) + len(b)
        metadata[d] = met
        points.append(p)
        bands.append(b)
        targets.append(truth[:, DELTA_INDEX])
        estimates.append(flag[:, DELTA_INDEX])
    m = {key: arrays(points, key, (14, 4)) for key in sorted(set().union(*points))}
    m.update(
        {
            "bounds-" + key: arrays(bands, key, (2, 14, 4))
            for key in sorted(set().union(*bands))
        }
    )
    m["observed"] = np.stack(targets)
    m["estimated"] = np.stack(estimates)
    m["issues"] = np.array(DATES[group])
    m["stations"] = np.array(list(IDS))
    np.savez_compressed(CACHE / (group + ".npz"), **m)
    save("support-" + group + ".json", metadata)
    print(group, len(m), len(targets), "issues")


if __name__ == "__main__":
    replay(sys.argv[1])
