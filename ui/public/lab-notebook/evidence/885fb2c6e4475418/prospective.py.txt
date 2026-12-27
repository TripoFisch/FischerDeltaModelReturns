"""Pre-issue Delta water temperature experiment. Reads no verification data."""

import argparse
from datetime import datetime
import gzip
import hashlib
import json
import math
from pathlib import Path
from statistics import mean
import sys
import time

import numpy as np

from availability import grid, water
from capture import DAY, END, FIELDS, HOUR, INFLOWS, SITES, series

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2] / "python"))
from fdmr_plugins.river_routing import heat  # noqa: E402

ORIGIN = END + HOUR
STEPS = 14 * 24


def weather(rows):
    """One NWS update through its first gap, with its last full day repeated."""
    coverage = grid(rows, ORIGIN)
    n = coverage["contiguous"]
    if n < 120:
        return coverage, {}
    values = {}
    for field in FIELDS:
        selected = {}
        for t, value, q, f in rows[field]:
            if not (ORIGIN <= t < ORIGIN + n * HOUR and 0 < f <= ORIGIN and (t - ORIGIN) % HOUR == 0):
                continue
            stamp = datetime.fromisoformat(q)
            if stamp.tzinfo is not None and int(stamp.timestamp()) == coverage["issue"] <= f:
                assert t not in selected and math.isfinite(value)
                selected[t] = value
        assert len(selected) == n
        hours = [selected[ORIGIN + i * HOUR] for i in range(n)]
        values[field] = np.array([hours[i] if i < n else hours[n - 24 + (i - n) % 24] for i in range(STEPS)])
    assert np.all((values["cloud_cover"] >= 0) & (values["cloud_cover"] <= 1))
    assert np.all(values["wind_speed"] >= 0)
    # The solar cycle continues at target times even when cloud cover must repeat.
    times = ORIGIN + HOUR * (np.arange(STEPS) + 0.5)
    values["sunlight"] = heat.sunlight(times, 38.05, -121.6, 1.524, values["cloud_cover"])
    return coverage, values


def controls(rows):
    bins = {}
    for t, value, _, f in rows:
        age = ORIGIN - t
        if 0 <= age < 25 * HOUR and 0 < f <= ORIGIN:
            bins.setdefault(age // HOUR, []).append((t, value))
    if len(bins) < 20 or not water(rows, ORIGIN)["ok"]:
        raise ValueError("insufficient recent water readings")
    latest, x = max(pair for values in bins.values() for pair in values)
    return dict(last_time=latest, last=x, mean25=mean(mean(x for _, x in values) for values in bins.values()))


def step(initial, values):
    x = initial["last"]
    result = []
    for k in range(STEPS):
        flux = heat.net_flux(
            x,
            values["air_temperature"][k],
            values["dew_point"][k],
            values["wind_speed"][k],
            values["sunlight"][k],
            values["cloud_cover"][k],
        )
        x += HOUR * (float(flux) / (heat.RHO_CP * 5.0) + (initial["mean25"] - x) / (5 * DAY))
        assert math.isfinite(x)
        result.append(x)
    return result


def forecast(data, captured):
    assert END < captured < ORIGIN == data["cutoff"]
    at_site, drivers = {}, {}
    for item, (source, site, field, unit) in zip(data["series"], series(), strict=True):
        assert item["key"] == [source, site, field]
        rows = item["rows"]
        if rows:
            assert item["unit"] == unit and len(rows) == len({row[0] for row in rows})
            assert all(
                0 < f <= captured and math.isfinite(x) and (source == "nws-forecast" or t <= captured)
                for t, x, _, f in rows
            )
        if source == "cdec":
            at_site[site] = rows
        if source == "nws-forecast":
            drivers[field] = rows
    coverage, values = weather(drivers)
    support = {s: water(rows, ORIGIN) for s, rows in at_site.items()}
    evidence = dict(
        origin=ORIGIN,
        weather=coverage,
        eligibility=support,
        checks=[s for s in SITES if support[s]["ok"]],
        inflows=[s for s in INFLOWS if support[s]["ok"]],
    )
    curves = {}
    if values:
        for site, rows in at_site.items():
            if support[site]["ok"]:
                fixed = controls(rows)
                curves[site] = dict(**fixed, heat=step(fixed, values))
    evidence["eligible"] = len(evidence["checks"]) >= 4 and bool(values)
    evidence["targets_per_site"] = STEPS if curves else 0
    return dict(
        metadata=evidence, units="degC", times=[ORIGIN + (k + 1) * HOUR for k in range(STEPS)], curves=curves
    )


def seal(path, destination):
    snapshot = path.read_bytes()
    source = json.loads(path.with_suffix(".receipt").read_bytes())
    assert path.name == source["filename"] and hashlib.sha256(snapshot).hexdigest() == source["sha256"]
    output = forecast(json.loads(gzip.decompress(snapshot)), source["retrieved"])
    meta = output["metadata"]
    meta.update(snapshot=source, sealed=math.ceil(time.time()))
    assert source["retrieved"] <= meta["sealed"] < ORIGIN
    blob = (json.dumps(output, indent=2, allow_nan=False) + "\n").encode()
    with destination.open("xb") as f:
        f.write(blob)
    assert time.time() < ORIGIN
    print(json.dumps(dict(**meta, file_sha256=hashlib.sha256(blob).hexdigest()), indent=2))


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("path", type=Path)
    p.add_argument("destination", type=Path)
    args = p.parse_args()
    seal(args.path, args.destination)
