"""Reduce the time-stamped station files to the fixed test windows, before scoring."""

import argparse
from collections import defaultdict
from datetime import datetime, timezone
import math
from statistics import fmean

from intake_columbia import (
    HERE,
    H,
    TARGET,
    axes,
    checked,
    coops,
    instant,
    locate,
    original_time,
    read,
    save,
    utc,
)

CYCLES = {"summer": (8, (1, 4, 7, 10, 13, 16)), "winter": (12, (1, 4, 7, 10))}


def hour_key(t):
    return datetime.fromtimestamp(t, timezone.utc).strftime("%m-%d %H")


def historical(folder, archive, extra, season):
    calendar = defaultdict(list)
    present = {}
    coverage = {}
    for year in range(2016, 2027):
        name = f"{TARGET}-{year}-{season}.json"
        values, excluded = coops(read(folder / "extra" / name), TARGET, extra[name]["url"])
        coverage[str(year)] = dict(n=len(values), exclusions=excluded)
        assert all(utc(t).startswith(str(year)) for t in values)
        if year < 2026:
            for t, x in values.items():
                calendar[hour_key(t)].append(x)
        else:
            present.update(values)
    key = f"{TARGET}-2026{CYCLES[season][0]:02}-hour.json"
    obs, _ = coops(read(folder / key), TARGET, archive[key]["url"])
    assert not obs.keys() & present.keys()
    present.update(obs)
    assert all(utc(t).startswith("2026") for t in present)
    means = {h: [len(v), fmean(v)] for h, v in calendar.items()}
    assert max(n for n, _ in means.values()) <= 10
    return dict(hourly=[[t, x] for t, x in sorted(present.items())], calendar=means, coverage=coverage)


def at_sensor(centres, values, depth):
    """No extrapolation. Return absolute profile limits independently of sensor readings."""
    assert len(values) == len(centres) == 10 and all(a < b for a, b in zip(centres, centres[1:]))
    if not centres[0] <= depth <= centres[-1] or not all(math.isfinite(x) and -2 <= x <= 40 for x in values):
        return None
    i = next(j for j in range(1, len(centres)) if centres[j] >= depth)
    w = (depth - centres[i - 1]) / (centres[i] - centres[i - 1])
    x = values[i - 1] + w * (values[i] - values[i - 1])
    return [x, min(values), max(values)]


def extract_profile(path, cycle, receipt, inventory):
    import h5py
    import numpy as np

    available = original_time(receipt)
    token = datetime.fromtimestamp(cycle, timezone.utc).strftime("%Y%m%d")
    assert receipt["url"].endswith(f"sscofs.t03z.{token}.stations.forecast.nc")
    assert cycle <= available < receipt["retrieved"]
    sensor = inventory["coops"][TARGET]["thermometer"]
    assert sensor["refdatum"] == "MLLW" and sensor["elevation"] == -2.39
    nominal = inventory["longview_msl_above_mllw"] - sensor["elevation"]
    reference = inventory["forecast"]["202608"]["sites"][TARGET]
    with h5py.File(path) as g:
        hours = axes(g, cycle)
        i = locate(g, "long")
        assert float(g["lat"][i]) == reference["lat"] and float(g["lon"][i]) - 360 == reference["lon"]
        layer = -g["siglay"][:, i].astype(float)
        assert np.all(np.diff(layer) > 0) and layer[0] > 0 and layer[-1] < 1
        height = g["zeta"][::10, i].astype(float) + float(g["h"][i])
        temperature = g["temp"][::10, :, i].astype(float)
        assert height.shape == (73,) and temperature.shape == (73, 10)
        offsets = np.abs(g["time"][::10] - g["time"][0] - np.arange(73) * H)
        output = []
        for step, t in enumerate(hours):
            if t <= available or height[step] <= 0 or not math.isfinite(height[step]):
                continue
            limits = at_sensor(list(layer * height[step]), temperature[step].tolist(), nominal)
            if limits is not None:
                output.append([t, *limits])
    return dict(
        cycle=cycle,
        available=available,
        end=hours[-1],
        immersion=nominal,
        max_clock_offset_seconds=float(max(offsets)),
        eligible=sum(t > available for t in hours),
        predictions=output,
    )


def collect(folder):
    inventory = read(HERE / "inventory.json")
    archive = inventory["receipts"]
    assert checked(folder, "fetch.jsonl") | checked(folder, "netcdf.jsonl") == archive
    extra = checked(folder / "extra", "fetch.jsonl") | checked(folder / "extra", "netcdf.jsonl")
    result = dict(
        additional=extra, columns=["target", "interpolated_c", "profile_min_c", "profile_max_c"], seasons={}
    )
    for season, (month, days) in CYCLES.items():
        case = historical(folder, archive, extra, season)
        profiles = []
        for day in days:
            cycle = instant(f"2026-{month:02}-{day:02}T03:00Z")
            key = f"sscofs-2026{month:02}{day:02}-03.nc"
            info = archive if day == 1 else extra
            path = folder / key if day == 1 else folder / "extra" / key
            if key not in info:
                profiles.append(dict(cycle=cycle, unavailable=True))
            else:
                profiles.append(extract_profile(path, cycle, info[key], inventory))
        case["profiles"] = profiles
        result["seasons"][season] = case
    return result


if __name__ == "__main__":
    from pathlib import Path

    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("folder", type=Path)
    payload = collect(p.parse_args().folder)
    save(HERE / "windows.json", payload)
    for k, item in payload["seasons"].items():
        print(k, len(item["hourly"]), len(item["calendar"]))
        print(
            [
                (utc(x["cycle"])[:10], x.get("eligible"), len(x.get("predictions", [])))
                for x in item["profiles"]
            ]
        )
