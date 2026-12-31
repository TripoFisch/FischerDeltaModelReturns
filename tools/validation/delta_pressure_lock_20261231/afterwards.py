"""Read later data only after the designated nominal window has elapsed."""
from __future__ import annotations

import argparse
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path
import time
from urllib.parse import urlencode
from urllib.request import urlopen

import numpy as np

from pilot_input import DAY, HERE, MODELS, SERVICE, levels, save, sf, validate
from atmosphere import stamp
from hindcast_data import STEP, extract
from skill import score


def acquire(folder, start, end):
    left, right = [datetime.fromtimestamp(t, levels.CIVIL).strftime("%Y-%m-%dT%H:%M") for t in (start, end)]
    params = dict(Stations="MRZ", SensorNums=1, dur_code="E", Start=left, End=right)
    urls = {fmt: levels.BASE+fmt+"DataServlet?"+urlencode(params) for fmt in ("CSV", "JSON")}
    t0, t1 = [datetime.fromtimestamp(t, timezone.utc).strftime("%Y%m%d %H:%M") for t in (start, end)]
    urls["air_pressure"] = SERVICE+urlencode(dict(product="air_pressure", station="9415102", application="sturgeon",
                                                  begin_date=t0, end_date=t1, time_zone="gmt",
                                                  units="metric", format="json"))
    folder.mkdir(exist_ok=False)
    records = {}
    for key, url in urls.items():
        with urlopen(url, timeout=30) as response:
            data = response.read(3_000_001)
        sf.require(len(data) < 3_000_001, "response too large")
        n = validate(data, key)
        path = folder / key
        with path.open("xb") as file:
            file.write(data)
        records[key] = dict(site="MRZ", format=key, url=url, records=n, received=int(time.time()),
                            sha256=sf.digest(path))
        save(folder / (key+".receipt"), records[key])
        time.sleep(.7)
    return records


def score_later(root, days, out):
    record = sf.read(HERE/"future-lock.json")
    sf.require(record == sf.read(root/"sealed/future-lock.json"), "changed issue")
    issue = record["trials"]["ecmwf_ifs"]["cutoff"]
    end = issue + days*DAY
    sf.require(time.time() >= end, "forecast window has not closed")
    files = {k: root/"sealed"/(k+".npz") for k in MODELS}
    for name, path in files.items():
        row = record["trials"][name]
        sf.require(row["cutoff"] == issue and row["sha256"] == sf.digest(path), "sealed forecasts")
    registry = acquire(out, record["first"], end)
    series = [levels.series(out/fmt, registry[fmt])[0] for fmt in ("CSV", "JSON")]
    a, b = series
    field = {t: a[t]*sf.FOOT for t in set(a) & set(b) if abs(a[t]-b[t]) <= .0001 and record["sealed"] < t <= end}
    t, y = extract(field, issue+STEP, end, STEP)
    pressure = sf.read(out/"air_pressure").get("data", [])
    counts = Counter(r["t"] for r in pressure)
    readings = {}
    for r in pressure:
        clock = stamp(r["t"])
        if counts[r["t"]] == 1 and r["f"] == "0,0,0" and r["v"] and record["sealed"] < clock <= end:
            x = float(r["v"])
            if 800 < x < 1100:
                readings[clock] = x
    dates, obs = extract(readings, issue+360, end, 360)
    p = obs[dates % 1800 == 0]
    ids = np.flatnonzero(np.isfinite(p))
    available = len(ids) >= 24 and len(np.unique(ids//2)) >= .8*days*24
    summary = dict(first=record["first"], sealed=record["sealed"], end=end, prospective_seconds=end-record["sealed"],
                   days_from_nominal_cutoff=days, pressure_samples=len(ids), pressure_support=available,
                   source=registry, prior=sf.digest(HERE/"future-lock.json"), scores={})
    for name, path in files.items():
        with np.load(path) as z:
            methods = {k: z[k][:len(t)] for k in ("control", "direct", "delayed")}
            supported, result = score(y, methods, np.arange(len(t)), 1)
            if supported["samples"] < 24:
                result = {}
            item = summary["scores"][name] = dict(coverage=supported, water=result)
            if available:
                delta = z["pressure"][2*ids+1]-p[ids]
                item["pressure_rms_hpa"] = float(np.sqrt(np.mean(delta**2)))
    save(out/"outcome.json", summary)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("root", type=Path)
    p.add_argument("days", type=int, choices=(1, 7, 14))
    p.add_argument("out", type=Path)
    score_later(**vars(p.parse_args()))
