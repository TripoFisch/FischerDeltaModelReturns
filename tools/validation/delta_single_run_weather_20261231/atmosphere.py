"""Supply immutable issue-time meteorology and separate verification records."""
from __future__ import annotations

from collections import Counter
from datetime import datetime, timezone

import numpy as np

from initialized import SITES, levels, init, sf
from hindcast_data import DAY, STEP, extract, hourly, quarters, future
from forward import fit, RHO, GRAVITY


def stamp(value):
    return int(datetime.fromisoformat(value).replace(tzinfo=timezone.utc).timestamp())


def distance_km(a, b):
    lat, lon = np.radians(a)
    y, x = np.radians(b)
    return float(12742*np.arcsin(np.sqrt(np.sin((y-lat)/2)**2 + np.cos(y)*np.cos(lat)*np.sin((x-lon)/2)**2)))


def retrieval(folder, label, registry):
    row = registry[label]
    file = folder / label
    sf.require(sf.digest(file) == row["sha256"], "response digest")
    return file, row


def cycle(folder, registry, site, key, issue, end, model):
    file, _ = retrieval(folder, key+"-"+model, registry)
    raw = sf.read(file)
    rows = raw if isinstance(raw, list) else [raw]
    sf.require(len(rows) == (1 if key.startswith("year") else len(SITES)), "station set")
    index = list(SITES).index(site)
    loc = rows[index]
    point = [loc["latitude"], loc["longitude"]]
    km = distance_km(SITES[site], point)
    sf.require(loc.get("location_id", index) == index and loc["utc_offset_seconds"] == 0 and
               loc["hourly_units"]["pressure_msl"] == "hPa", "weather metadata")
    times = np.array([stamp(t) for t in loc["hourly"]["time"]])
    trace = np.array(loc["hourly"]["pressure_msl"], dtype=float)
    sf.require(times[0] == init(issue) <= issue - DAY//2 and np.all(np.diff(times) == 3600), "issue time")
    select = (times >= issue) & (times <= end)
    p, t = trace[select], times[select]
    meta = dict(initialized=int(times[0]), age_hours=int((issue-times[0])//3600),
                point=point, km=km, usable_hours=int(np.isfinite(p).sum()))
    if km > 40 or not len(t) or t[0] != issue or t[-1] != end or not np.all((p > 800) & (p < 1100)):
        return None, meta
    return np.interp(np.arange(issue, end+1, STEP), t, p), meta


def earlier_series(folder, key, registry):
    tables, source = [], {}
    for fmt in ("JSON", "CSV"):
        file, row = retrieval(folder, key + "-" + fmt, registry)
        records, info = levels.series(file, dict(row, format=fmt, site="MRZ"))
        tables.append(records)
        source[fmt] = info
    a, b = tables
    overlap = set(a) & set(b)
    field = {t: a[t]*sf.FOOT for t in overlap if abs(a[t]-b[t]) <= .0001}
    source.update(single_format=len(set(a) ^ set(b)), conflicting=len(overlap)-len(field), valid=len(field))
    data = [field]
    for product in ("air_pressure", "predictions"):
        file, row = retrieval(folder, key+"-"+product, registry)
        if product == "air_pressure" and row["records"] == 0:
            source[product] = 0
            data.append({})
            continue
        items = sf.read(file)["predictions" if product == "predictions" else "data"]
        sf.require(len(items) == row["records"], "row count")
        counts = Counter(x["t"] for x in items)
        values = {}
        for value in items:
            if counts[value["t"]] != 1 or any(z != "0" for z in value.get("f", "0").split(",")):
                continue
            try:
                number = float(value["v"])
            except (TypeError, ValueError):
                continue
            if not np.isfinite(number) or (product == "air_pressure" and not 800 < number < 1100):
                continue
            values[stamp(value["t"])] = number
        data.append(values)
        source[product] = len(values)
    return tuple(data), source


def lookback(series, site, issue, end):
    y, p, tide = series
    t0 = issue-7*DAY
    heights = quarters(y, t0, issue, STEP if site == "MRZ" else 360)
    pressure = quarters(p, t0, issue, 360)
    astronomy = np.array([tide.get(t, np.nan) for t in range(t0, end+9*STEP, STEP)])
    sf.require(np.isfinite(astronomy).all(), "complete astronomy")
    return heights, pressure, astronomy


def issue_forecasts(past, predicted, site):
    y, p, astronomy = past
    fit_rate, p_rate = hourly(y), hourly(p)
    info = dict(level=fit_rate, pressure=p_rate, cutoff=bool(np.isfinite(y[-1]) and np.isfinite(p[-1])))
    if min(fit_rate, p_rate) < .80 or not info["cutoff"]:
        return None, info
    i = len(y)-1
    wave, offset, adjusted = fit(y, astronomy, 7)
    base = wave[i:i+len(predicted)] + offset
    h = np.arange(len(predicted))/4
    blend = np.maximum(0., 1 - h/24)
    control = base + (y[-1] - base[0])*blend
    equilibrium = -100. * (predicted - np.nanmean(p)) / (RHO * GRAVITY)
    correction = equilibrium - equilibrium[0]*blend
    delayed = np.empty_like(equilibrium)
    delayed[0] = equilibrium[0]
    keep = np.exp(-.25/6)
    for j in range(1, len(delayed)):
        delayed[j] = keep*delayed[j-1] + (1-keep)*equilibrium[j]
    ramp = np.clip((336-h)/168, 0., 1.)
    estimates = dict(control=control, direct=control+correction,
                     delayed=control+delayed-delayed[0]*blend, fade=control+ramp*correction)
    for name, level in estimates.items():
        sf.require(np.isfinite(level).all() and abs(level[0]-y[-1]) < 1e-10, "handoff")
        estimates[name] = np.maximum(0., level[1:]) if site == "MRZ" else level[1:]
    estimates.update(pressure=predicted[1:], pressure_hold=np.full(len(predicted)-1, p[-1]))
    return estimates, dict(info, adjustment=adjusted, p_mean=float(np.nanmean(p)), p_now=float(p[-1]),
                           forecast_now=float(predicted[0]))


def outcomes(series, site, issue, end):
    water = future(series[0], site, issue, end)
    t, pressure = extract(series[1], issue+360, end, 360)
    return water, pressure[t % STEP == 0]
