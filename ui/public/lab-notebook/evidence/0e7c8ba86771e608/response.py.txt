"""Measure alternative source budgets and compare freshwater demand to the DTO index."""
from pathlib import Path
import sys
import tomllib

import numpy as np

from grid import DAY, HOUR, check, clock, cycle, db, save
from supply import TEMP, SALT
from seal import HIST_END, NAMES, raw_times, source
from verification import aligned, observed_depth, sealed, sensors, series, values


def outflow(base):
    conn = db(base/"mesh-history/store/fdmr.sqlite")
    try:
        return {t//DAY:v for t, v in conn.execute(
            "SELECT t, value FROM obs JOIN series ON series.id=series_id WHERE site='DTO' "
            "AND source='cdec' AND parameter='net_outflow' AND unit='m3/s' AND value IS NOT NULL")}
    finally:
        conn.close()


def accounting(rows, index):
    flags = {}
    checks = [r["audit"] for r in rows]
    flags["closure"] = max([a["water"] for a in checks] + [
        a[k]["content_error"] for a in checks for k in ("raw", "corrected", "diluted") if k in a])
    heat = [a["heat"] for a in checks if "heat" in a]
    if heat:
        flags.update(heat_closure=max(h["energy_residual"] for h in heat),
                     requested_cap=sum(h["excessive"] for h in heat), inputs=48*len(heat),
                     limited=sum(h["heat_bound"] for h in heat),
                     updates=sum(h["heat_steps"] for h in heat),
                     peak=max(h["peak"] for h in heat))
    fresh = []
    for row in rows:
        if "fresh_m3s" in row["audit"]:
            day = row["anchor"]//DAY
            fresh.append([row["anchor"], row["audit"]["fresh_m3s"], index.get(day)])
    flags["fresh_vs_dto"] = fresh
    return flags


def examine(site, name, values_by_time, station, depths, limits, original, initial, model,
            methods=None, max_age=6*HOUR):
    rows = [r for r in values_by_time if name in r["forecast"]]
    if not rows:
        return {"issues":0}
    j = NAMES.index(name)
    samples = []
    for row in rows:
        a = row["anchor"]
        n = row["steps"]
        meta = row["input"][name]
        check(meta["t"] <= meta["published"] < a and a-meta["t"] <= max_age, "late history")
        time = a+np.arange(1, n+1)*HOUR
        pred = np.asarray(row["forecast"][name])
        check(pred.shape == (n, len(methods or (TEMP, SALT)[j])), "method count")
        ref = values(original[a])[:, :, j]
        check(np.allclose(pred[:, :3], ref[:, [0, 1, -1]], rtol=0, atol=1.e-10),
              "shared raw experiment changed")
        samples.append(dict(time=time, lead=np.arange(1, n+1), candidate=pred[:, :, None],
                            node=model[(time-initial)//HOUR, j:j+1],
                            immersion=np.array([depths.get(t, np.nan) for t in time]),
                            target=np.array([[station.get(t, [np.nan, np.nan])[j]] for t in time])))
    combined = {k:np.concatenate([r[k] for r in samples]) for k in samples[0]}
    if site == "exploratorium-seabird":
        obs = {t:[r[j]] for t, r in station.items()}
        combined = aligned(combined, obs)
    result = series(combined, "target", 0, limits, True, site == "SCQC1" and j == 0)
    if site == "SCQC1" and j == 1:
        # Reuse the temperature-independent selection while explicitly disabling thermal checks.
        for key, mask in (("low", combined["immersion"] <= 1.),
                          ("high", combined["immersion"] >= 1.8)):
            part = {k:r[mask] for k, r in combined.items()}
            result[key] = series(part, "target", 0, limits, False, False)["all"]
    result["issues"] = len(rows)
    return result


def verify(base, dest):
    previous, archived = sealed(dest, "history")
    specs, extra = sealed(dest, "supply")
    check(specs["original"] == previous["sha256"], "different archive")
    reaches, _, _ = cycle(base)
    stations = previous["stations"]
    limits = tomllib.loads((base/"model/regions/sf-bay-delta/fishing.toml").read_text())[
        "green_sturgeon"]["temperature_c"]
    start = clock("2026-12-19T00:00Z")
    obs = sensors(base, stations, start, HIST_END)
    depths, _ = observed_depth(base/"china219/SCQC1.ocean", obs["SCQC1"])
    index = outflow(base)
    raw = source(reaches, raw_times(start, HIST_END))
    result = dict(seal=specs["sha256"], cases={})
    for (_, site, radius), rows in sorted(extra.items()):
        original = {r["anchor"]:r for r in archived["archive", site, radius]}
        model = raw[:, stations[site]["node"]]
        data = result["cases"][site] = {"audit":accounting(rows, index)}
        for name in stations[site]["fields"]:
            data[name] = examine(site, name, rows, obs[site], depths, limits, original, start, model)
    return result


if __name__ == "__main__":
    root, private = map(Path, sys.argv[1:3])
    result = verify(root, private)
    save(private/"response.json", result)
    print(result["cases"]["SCQC1"]["salinity"]["all"]["rmse"])
