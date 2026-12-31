"""Repeat the independent-site scores and test timing with less tidal ambiguity."""
from collections import Counter
import gzip
import json
from pathlib import Path
import sys

import numpy as np

from grid import DAY, HOUR, check, db, digest, save
from network import KINDS
from origins import METHODS, START, STOP
from recovery import ALL
from timing import BREAK, THRESHOLD, event, events, frozen, observations, region, site_score, tracks


def libraries(dest):
    data, receipt = frozen(dest)
    ext = json.loads((dest/"recovered.json").read_bytes())
    path = dest/"enriched.jsonl.gz"
    check(ext["original"] == receipt["digest"] and ext["digest"] == digest(path), "digest")
    sets = dict(original={}, recovered={})
    with gzip.open(path) as stream:
        for line in stream:
            r = json.loads(line)
            key = r["kind"], r["site"], r["start"]
            check(r["site"] not in r["donors"] and key not in sets[r["mode"]], "self or duplicate")
            sets[r["mode"]][key] = r
    for key, row in data.items():
        for variant in sets.values():
            check(key in variant, "missing case")
        first, later = sets["original"][key], sets["recovered"][key]
        check(np.array_equal(np.array(first["pred"])[:, :len(METHODS)], row["pred"]),
              "changed existing comparisons")
        # An added gauge cannot become a predictor of itself.
        if first["donors"] == later["donors"]:
            check(first["pred"] == later["pred"], "changed with no new donor")
    return sets, receipt, ext


def windows(rows):
    for t0, band, times, y, x in rows:
        for offset in (0, 12*HOUR):
            left = t0+(band-1)*DAY+offset
            use = (left < times) & (times <= left+12*HOUR)
            if use.any():
                yield left, 1, times[use], y[use], x[use]


def assess(records):
    """First eligible window per site, sign and interval. Count precise detected times."""
    if not records:
        return dict(total=0)
    unique = {}
    for site, row in records:
        unique.setdefault((site, row["day"], row["sign"]), row)
    rows = list(unique.values())
    report = events(rows, pooled=True)
    positives = [r for r in rows if r["actual"]]
    if positives:
        detected = np.stack([r["issued"] for r in positives])
        penalties = np.stack([r["penalty"] for r in positives])
        duration = (detected*penalties).sum(axis=0)
        n = detected.sum(axis=0)
        report["detected_hours"] = [float(round(total/m, 6)) if m else None
                                    for total, m in zip(duration, n)]
    return report


def scores(groups, stations, conn, kind, methods=ALL):
    totals, checks, sites = [], [], {}
    pulses = {label:[] for label in ("regular", "large", "half")}
    observed = set()
    for spec in stations:
        name, i = spec["id"], spec["index"]
        series = {s:groups[kind, i, s] for s in range(START, STOP+1, DAY) if (kind, i, s) in groups}
        samples = tracks(series, *observations(conn, spec, kind), methods=methods)
        result = site_score(samples, kind)
        totals.append(result)
        if spec["check"]:
            checks.append(result)
        sites[name] = result["unique"]
        if result["unique"]["value"]["n"]:
            observed.add(i)
        for label, data, cutoff, hours in (
                ("regular", samples, THRESHOLD[kind], 24),
                ("large", samples, 1.5 if kind == "salinity" else .5, 24),
                ("half", windows(samples), THRESHOLD[kind], 12)):
            pulses[label].extend((name, row) for row in event(data, cutoff, hours))
    aggregate = {key:region(totals, key, methods) for key in ("unique", "pooled", "day1", "day2",
                                                         "early", "late")}
    aggregate["checks"] = region(checks, "unique", methods)
    aggregate["sites"] = sites
    aggregate["timing"] = {
        label:{"all":assess(rows),
               "early":assess([(name, row) for name, row in rows if row["day"] < BREAK]),
               "late":assess([(name, row) for name, row in rows if row["day"] >= BREAK]),
               "checks":assess([(name, row) for name, row in rows
                                 if any(st["id"] == name and st["check"] for st in stations)])}
        for label, rows in pulses.items()}
    check(aggregate["unique"]["event"]["events"] == aggregate["timing"]["regular"]["all"]["events"],
          "different event support")
    forecast = [r for (k, i, t), r in groups.items() if k == kind and i in observed]
    aggregate["diagnostics"] = dict(
        node_hours=sum(len(r["pred"]) for r in forecast),
        active_receipts=sorted(Counter(len(r["donors"]) for r in forecast).items()),
        phase_fallback=sum(r["phase_fallback"] for r in forecast),
        moving_fallback=sum(r["moving_fallback"] for r in forecast),
        storage_fallback=sum(r["storage_fallback"] for r in forecast),
        clip_counts=np.sum([r["clipped"] for r in forecast], axis=0).tolist())
    return aggregate


def analysis(base, dest):
    sets, receipt, extended = libraries(dest)
    conn = db(base/"mesh-history/store/fdmr.sqlite")
    report = dict(original_digest=receipt["digest"], recovered_digest=extended["digest"],
                  methods=ALL)
    try:
        for label, inputs in sets.items():
            report[label] = {kind:scores(inputs, receipt["stations"], conn, kind) for kind in KINDS}
    finally:
        conn.close()
    return report


if __name__ == "__main__":
    root, private = map(Path, sys.argv[1:3])
    result = analysis(root, private)
    save(private/"sensitivity.json", result)
    print(result["recovered"]["salinity"]["unique"]["value"]["rmse"])
