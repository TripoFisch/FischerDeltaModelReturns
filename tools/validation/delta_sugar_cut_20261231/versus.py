"""Same sensor, same target, same period. No infill or fit to a model."""
from __future__ import annotations

import argparse
from collections import defaultdict
import csv
from pathlib import Path

import numpy as np

from entrance import CASES, CROSSING, FOOT, HERE, PRIOR, digest, read, require, write
from quality import paired, SENSORS
from library import confirm_clock, series
from compare import components

TARGETS = {20: ("flow", "up", "down", "quarter"), 21: ("velocity",), 100: ("ec", "cell", "neighbor")}
UNITS = {20: FOOT**3, 21: FOOT, 100: 1.}


def observations(folder, key, meta):
    mapping = read(folder / "retrieval.json")
    require(mapping == read(HERE / "retrieval.json"), "changed receipt")
    result = {}
    for sensor in SENSORS:
        result[sensor] = paired(folder, mapping["responses"], key, sensor, meta)
    return result


def records(folder, case):
    original = read(HERE / "entrance-lock.json")
    comparator = read(HERE / "hydro-lock.json")
    retrieval = read(HERE / "retrieval.json")
    require(comparator["own"] == retrieval["lock"] == digest(HERE / "entrance-lock.json"), "changed issue")
    require(all(r["received"] > original["sealed"] for r in retrieval["responses"].values()), "order")
    for path in (CROSSING, HERE / "crossing.py", HERE / "entrance.py", PRIOR / "sealed.json", PRIOR / "seal.py"):
        require(digest(path) == original["inputs"][path.name], "prior changed")
    require(comparator["code"] == digest(HERE / "hydro_pair.py"), "comparator changed")
    meta = original["runs"][case]
    sources = {}
    for tag, directory, lock in (("sturgeon", "sealed", original), ("dsm2", "hydro", comparator)):
        item = lock["runs"][case]
        require(all(meta[k] == item[k] for k in ("issue", "end", "targets")), "unpaired period")
        file = folder / directory / (case + ".npz")
        require(digest(file) == item["sha256"], "unsealed estimate")
        with np.load(file) as z:
            signals = {k: z[k] for k in z.files}
        np.testing.assert_array_equal(signals["time"], np.arange(meta["issue"]+900, meta["end"]+1, 900))
        sources[tag] = signals
    return meta, sources


def support(q, v, h):
    both = np.isfinite(q) & np.isfinite(v)
    signed = both & (abs(q) > 5) & (abs(v) > .01)
    record = dict(flow_velocity=int(both.sum()), sign_test=int(signed.sum()),
                  opposite=int(np.sum(q[signed] * v[signed] < 0)))
    for name, mask in (("flow_reported", np.isfinite(q)), ("flow_missing", ~np.isfinite(q))):
        z = h[np.isfinite(h) & mask]
        record[name] = dict(hours=len(z) / 4., stage_mean_ft=float(z.mean()) if len(z) else None,
                            below_2ft=int((z < 2).sum()))
    return record


def evaluate(obs, forecast, ids, flow):
    measured = obs[ids]
    values = forecast[ids]
    difference = values - measured
    j = np.argmax(abs(difference))
    report = components(difference, ids)
    report.update(observed=float(measured.mean()), estimate=float(values.mean()),
                  drop_worst_bias=float(np.delete(difference, j).mean()),
                  drop_worst_rms=float(np.sqrt(np.mean(np.delete(difference, j)**2))))
    hourly = ids % 4 == 3
    if np.sum(hourly) > 1:
        e = difference[hourly]
        report.update(hourly_n=int(hourly.sum()), hourly_bias=float(e.mean()), hourly_rms=float(np.sqrt(np.mean(e**2))))
    for shift, suffix in ((-4, "earlier"), (4, "later")):
        ok = (ids + shift >= 0) & (ids + shift < len(obs))
        x = forecast[ids[ok] + shift] - measured[ok]
        if len(x):
            report[suffix + "_rms"] = float(np.sqrt(np.mean(x * x)))
            same = difference[ok]
            report[suffix + "_control"] = float(np.sqrt(np.mean(same * same)))
    if flow:
        strong = abs(measured) > 5
        same = np.sign(measured) == np.sign(values)
        report.update(same_sign=int(same.sum()), strong=int(strong.sum()), inward=int((measured < -5).sum()),
                      predicted_inward=int((values < -5).sum()),
                      strong_same=int((strong & same & (abs(values) > 5)).sum()),
                      opposite=int((strong & ~same & (abs(values) > 5)).sum()))
    return report


def collect(case, source, data, estimates, supported):
    results = []
    for sensor, fields in TARGETS.items():
        if sensor not in data:
            continue
        obs, hold, _ = data[sensor]
        ids = np.flatnonzero(np.isfinite(obs))
        hours = len(set(ids // 4))
        expected = len(obs) // 4
        eligible = bool(len(ids) >= 24 and hours >= .8 * expected and supported)
        if len(ids) < 24:
            continue
        common = dict(case=case, source=source, sensor=sensor, n=len(ids), hours=hours, expected=expected,
                      eligible=eligible)
        for name, arrays in estimates.items():
            scale = UNITS[sensor] if name == "sturgeon" else 1.
            for field in fields:
                if field not in arrays:
                    continue
                values = arrays[field] / scale
                require(np.isfinite(values).all(), "invalid prediction")
                results.append(dict(**common, solver=name, signal=field, **evaluate(obs, values, ids, sensor == 20)))
        if hold is not None:
            h = np.full(len(obs), hold)
            results.append(dict(**common, solver="hold", signal=fields[0], **evaluate(obs, h, ids, sensor == 20)))
    return results


def summarize(rows):
    output = {}
    groups = defaultdict(list)
    for row in rows:
        if row["eligible"]:
            groups[row["source"], row["signal"]].append(row)
    for (source, field), matches in groups.items():
        by = defaultdict(dict)
        for row in matches:
            by[row["case"]][row["solver"]] = row
        own = [x["sturgeon"] for x in by.values()]
        result = output.setdefault(source, {}).setdefault(field, {})
        result.update(cases=len(own), pairs=sum(x["n"] for x in own),
                      **{k: float(np.mean([x[k] for x in own])) for k in ("rms", "sustained", "variation", "bias")})
        if field == "flow":
            result.update(**{k: int(sum(x[k] for x in own)) for k in ("same_sign", "strong", "strong_same", "opposite")})
        for solver in ("dsm2", "hold"):
            pairs = [x for x in by.values() if solver in x]
            if not pairs:
                continue
            a, b = [np.array([x[k]["rms"] for x in pairs]) for k in ("sturgeon", solver)]
            ref = dict(cases=len(a), sturgeon=float(a.mean()), reference=float(b.mean()),
                       wins=int((a < b).sum()), wins5=int((a < .95 * b).sum()), losses5=int((a > 1.05 * b).sum()))
            if field == "flow":
                ref.update(**{k: int(sum(x[solver][k] for x in pairs))
                              for k in ("same_sign", "strong", "strong_same", "opposite")})
            result[solver] = ref
    return output


def compare(folder, out):
    require(read(folder / "wdl/library.json") == read(HERE / "library.json"), "library source")
    reviewed, flags = series(folder / "wdl")
    checks = {}
    rows = []
    for key in CASES:
        meta, estimates = records(folder, key)
        field = observations(folder / "observations", key, meta)
        alt = reviewed[key]
        clock = confirm_clock(field[1][0], alt[1][0])
        checks[key] = dict(cdec={s: y[2] for s,y in field.items()}, wdl_flat={s: y[2] for s,y in alt.items()},
                           wdl_clock=clock, support={})
        for source, data, ok in (("cdec", field, True), ("wdl", alt, clock["verified"])):
            checks[key]["support"][source] = support(*(data[s][0] for s in (20, 21, 1)))
            rows.extend(collect(key, source, data, estimates, ok))
    out.mkdir(exist_ok=False)
    columns = list(dict.fromkeys(k for r in rows for k in r))
    with (out / "paired.csv").open("x", newline="") as f:
        table = csv.DictWriter(f, fieldnames=columns, lineterminator="\n")
        table.writeheader()
        table.writerows(rows)
    write(out / "coverage.json", dict(starts=checks, library_quality_counts=flags))
    write(out / "scores.json", summarize(rows))


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("folder", type=Path)
    p.add_argument("out", type=Path)
    compare(**vars(p.parse_args()))
