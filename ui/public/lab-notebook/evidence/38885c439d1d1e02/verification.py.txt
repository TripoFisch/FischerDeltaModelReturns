"""Independent reads of numerical and measured targets, after checking both seals."""
from collections import Counter, defaultdict
import gzip
import json
from pathlib import Path
import sys
import tomllib

import numpy as np

from grid import HOUR, Patch, check, clock, cycle, db, digest, save
from seal import CANDIDATES, HIST_END, NAMES, earlier, issued, raw_times, source
from tools.validation.china_camp_depth_20261231.depth import parse


def sealed(dest, key):
    receipt = json.loads((dest/(key+".json")).read_bytes())
    path = dest/(key+".jsonl.gz")
    check(receipt["sha256"] == digest(path), "prediction digest")
    groups = defaultdict(list)
    with gzip.open(path) as f:
        for raw in f:
            row = json.loads(raw)
            groups[row["case"], row["site"], row["radius"]].append(row)
    check(Counter(row["case"] for items in groups.values() for row in items) == receipt["n"],
          "case count")
    return receipt, groups


def sensors(base, specifications, first, last, cutoff=None):
    conn = db(base/"mesh-history/store/fdmr.sqlite")
    records = {}
    try:
        for site, info in specifications.items():
            data = defaultdict(lambda:[np.nan, np.nan])
            for j, (param, unit) in enumerate((("water_temperature", "degC"), ("salinity", "psu"))):
                if NAMES[j] not in info["fields"]:
                    continue
                matches = conn.execute("SELECT id,unit FROM series WHERE source=? AND site=? "
                                       "AND parameter=?", (info["source"], site, param)).fetchall()
                check(len(matches) == 1 and matches[0][1] == unit, "missing unit")
                for t, v in conn.execute(
                        "SELECT t,value FROM obs WHERE series_id=? AND t>=? AND t<=? "
                        "AND value IS NOT NULL AND fetched_at>=t AND (? IS NULL OR fetched_at<=?)",
                        (matches[0][0], first, last, cutoff, cutoff)):
                    if np.isfinite(v):
                        data[t][j] = v
            records[site] = data
    finally:
        conn.close()
    return records


def observed_depth(path, data):
    provisional = parse(path.read_bytes())
    checked = Counter()
    depths = {}
    for t, (water, salt) in data.items():
        if t not in provisional:
            checked["missing"] += 1
            continue
        depth, value, psu = provisional[t]
        if None in (depth, value, psu):
            checked["unreported"] += 1
        elif water != value or psu != salt:
            checked["revised"] += 1
        elif depth <= 0:
            checked["nonpositive"] += 1
        else:
            depths[t] = depth
            checked["paired"] += 1
    return depths, checked


def values(row):
    f = row["forecast"]
    group, count = row["group"], row["steps"]
    trials = np.array(f["model"])[:, :, group, :]
    x = np.stack([np.tile(f["initial_node"], (count, 1)), f["periodic_node"],
                  np.tile(f["initial_box"][group], (count, 1)),
                  np.array(f["periodic_box"])[:, group]], axis=1)
    return np.concatenate((x, trials), axis=1)


def samples(rows, first, node, bulk, depth, actual, depths):
    data = defaultdict(list)
    for case in sorted(rows, key=lambda e:e["anchor"]):
        anchor, count = case["anchor"], case["steps"]
        time = anchor+HOUR*np.arange(1, count+1)
        ix = (time-first)//HOUR
        check(ix.min() >= 0 and ix.max() < len(node), "verification horizon")
        led = np.asarray(case["forecast"]["level"])
        for k, v in dict(time=time, lead=np.arange(1, count+1), candidate=values(case),
                        node=node[ix], bulk=bulk[ix], source_depth=depth[ix], level=led,
                        target=np.array([actual.get(t, [np.nan, np.nan]) for t in time]),
                        immersion=np.array([depths.get(t, np.nan) for t in time])).items():
            data[k].append(v)
    return {k:np.concatenate(v) for k, v in data.items()}


def aligned(bundle, obs):
    """Pier observations only. Use the issued predictions on either side of each time."""
    legal = np.flatnonzero(np.diff(bundle["time"]) == HOUR)
    readings = bundle["time"][legal]+17*60
    result = {k:(1.-17./60)*a[legal]+(17./60)*a[legal+1] for k, a in bundle.items()
              if k not in ("time", "target")}
    result["time"] = readings
    absent = np.full(bundle["target"].shape[1], np.nan)
    result["target"] = np.array([obs.get(t, absent) for t in readings])
    return result


def differences(data):
    ix = np.flatnonzero(np.diff(data["time"]) == HOUR)
    return {k:a[ix+1] if k in ("time", "lead") else a[ix+1]-a[ix] for k, a in data.items()}


def metric(bundle, measurements, estimates, valid, bounds=None, detailed=False):
    ok = valid & np.isfinite(measurements)
    if not ok.any():
        return dict(n=0, unique=0)
    t = bundle["time"][ok]
    _, ix = np.unique(t, return_index=True)
    record = dict(n=len(t), unique=len(ix))
    if len(ix) < 24 and not detailed:
        return record
    error = estimates[ok]-measurements[ok, None]
    check(np.isfinite(error).all(), "invalid forecast")
    record["rmse"] = np.sqrt((error[ix]**2).mean(axis=0)).round(6).tolist()
    record["bias"] = error[ix].mean(axis=0).round(6).tolist()
    if detailed:
        record["pooled"] = np.sqrt((error**2).mean(axis=0)).round(6).tolist()
    if bounds is not None:
        lo, hi = bounds
        truth = (measurements[ok][ix] >= lo) & (measurements[ok][ix] <= hi)
        pred = estimates[ok][ix]
        inside = (pred >= lo) & (pred <= hi)
        record["extra"] = (inside & ~truth[:, None]).sum(axis=0).tolist()
        record["missed"] = (~inside & truth[:, None]).sum(axis=0).tolist()
    return record


def series(data, ref, j, bounds, full, camp, numerical=False, hindsight=True):
    all_steps = np.ones(len(data["time"]), bool)

    def test(subset, valid, thresholds=None, verbose=False):
        prediction = subset["candidate"][:, :, j]
        if ref == "target" and hindsight:
            prediction = np.column_stack([prediction, subset["node"][:, j]])
        return metric(subset, subset[ref][:, j], prediction, valid, thresholds, verbose)

    limits = bounds if j == 0 and camp and ref == "target" else None
    report = {"all":test(data, all_steps, limits, hindsight)}
    if not report["all"]["n"] or not full:
        return report
    if not numerical:
        lead = data["lead"]
        for key, valid in (("h1_48", lead <= 48), ("h49_168", (lead > 48) & (lead <= 168)),
                           ("h169_plus", lead > 168)):
            report[key] = test(data, valid, limits)
    if ref == "target":
        diff = differences(data)
        report["changes"] = test(diff, np.ones(len(diff["time"]), bool))
        if camp:
            report["low"] = test(data, data["immersion"] <= 1., limits)
            report["high"] = test(data, data["immersion"] >= 1.8, limits)
    return report


def one(site, field, rows, patch, reference, sensors, depths, thermal):
    t0, flow, quality = reference
    _, means = patch.volumes(flow[:, :, 0]+patch.depth, quality)
    h = flow[:, patch.node, 0]+patch.depth[patch.node]
    data = samples(rows, t0, quality[:, patch.node], means[:, patch.gauge], h,
                   sensors[site], depths if site == "SCQC1" else {})
    result = {}
    camp, full = site == "SCQC1", patch.radius == 5000
    withheld = rows[0]["case"] == "withhold"
    for j, name in enumerate(NAMES):
        item = result[name] = {}
        for key in ("node", "bulk"):
            item[key] = series(data, key, j, thermal, full, camp, withheld)
        if withheld or name not in field:
            continue
        item["station"] = series(data, "target", j, thermal, full, camp)
        if site == "exploratorium-seabird":
            item["bracket"] = series(aligned(data, sensors[site]), "target", j, thermal, full, camp)
    if camp and not withheld:
        changes = differences(data)
        for col, group in (("stage", data), ("rise", changes)):
            levels = np.column_stack([group["level"], group["source_depth"]])
            result[col] = metric(group, group["immersion"], levels, np.ones(len(levels), bool))
    return result


def budget(rows):
    tests = [r["audit"] for r in rows]
    result = {k:max(t[k] for t in tests) for k in ("content_error", "water_error", "outside")}
    for key in ("gross_m3", "projection_m3", "opposing_m3", "through_shoal_m3", "shoal_prism_m3"):
        result[key] = sum(t[key] for t in tests)
    result["fraction"] = result["projection_m3"]/result["gross_m3"]
    result["largest"] = max(t["correction"] for t in tests)
    result["flagged"] = sum(t["correction"] > .25 for t in tests)
    result["min_water"] = np.min([t["volume_min"] for t in tests], axis=0).tolist()
    result["max_water"] = np.max([t["volume_max"] for t in tests], axis=0).tolist()
    return result


def verify(base, dest):
    history, groups = sealed(dest, "history")
    live, current = sealed(dest, "issued")
    check(history["stations"] == live["stations"], "station definitions changed")
    groups.update(current)
    links = live["stations"]
    reach, _, _ = cycle(base)
    limits = tomllib.loads((base/"model/regions/sf-bay-delta/fishing.toml").read_text())[
        "green_sturgeon"]["temperature_c"]
    start = clock("2026-12-19T00:00Z")
    measured = sensors(base, links, start, HIST_END)
    ndbc = base/"china219/SCQC1.ocean"
    depth, survey = observed_depth(ndbc, measured["SCQC1"])
    a = raw_times(start, HIST_END)
    b = raw_times(clock(live["withhold_hour"]), clock(live["through"]))
    truth = dict(archive=(a[0], earlier(base, reach, a[0], a[-1]), source(reach, a)),
                 withhold=(b[0], issued(reach, b, "flow", ["level", "u", "v"]), source(reach, b)))
    result = dict(history=history["sha256"], issued=live["sha256"], ndbc=digest(ndbc),
                  provisional=survey, limits=limits, methods=CANDIDATES)
    for (key, site, radius), rows in groups.items():
        section = result.setdefault(key, {}).setdefault(radius, {})
        patch = Patch.connected(reach.mesh, links[site]["node"], radius)
        stats = section[site] = {"balance":budget(rows)}
        if key in truth:
            stats.update(one(site, links[site]["fields"], rows, patch, truth[key], measured,
                             depth, limits))
    return result


if __name__ == "__main__":
    root, private = map(Path, sys.argv[1:3])
    report = verify(root, private)
    save(private/"verification.json", report)
    print(report["provisional"], report["archive"][5000]["SCQC1"]["rise"])
