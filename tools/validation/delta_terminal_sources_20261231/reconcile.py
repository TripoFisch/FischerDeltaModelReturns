"""Join sealed source runs to exact-clock observations and direct QUAL pairs."""
from __future__ import annotations

import argparse
from collections import defaultdict
import csv
from pathlib import Path

import numpy as np

from terminal import ARMS, CASES, HERE, LOCATIONS, SAMPLING, STATIONS, digest, read, require, write
from compare import components, paired_reference, readings, REFERENCE

SALT = tuple(a for a in ARMS if a != "tag")


def direction(records, meta):
    """One count per 5 min flux interval. Positive leaves node 151 for channel 185."""
    q = records["flow"]
    require(len(q) == len(records["records"]) and np.all(np.diff(records["records"]) == 300),
            "flow axis")
    require(np.max(np.abs(q - records["external"] - records["diversion"] - records["seepage"])) < 1e-6,
            "terminal budget")
    data = dict(external_m3=float(records["external"].sum() * 300),
                diversion_m3=float(-records["diversion"].sum() * 300),
                seepage_m3=float(-records["seepage"].sum() * 300),
                excess_m3=float(q.sum() * 300), max_error_m3s=meta["water_error_m3s"],
                directions={})
    for key, valid in (("into_channel", q > 0), ("toward_pump", q < 0), ("slack", q == 0)):
        if not valid.any():
            continue
        terms = data["directions"][key] = dict(intervals=int(valid.sum()), q_m3s=float(q[valid].mean()))
        for signal in ("tag", "control", "fresh", "return"):
            terms[signal] = {k: float(col.mean()) for k, col in zip(
                LOCATIONS, records[signal][valid].T, strict=True)}
        terms["source_ec"] = float(records["concentration"][valid].mean())
        terms["node_tag_excess"] = float((records["tag"][valid, 0] - records["tag"][valid, 1]).mean())
        terms["node_tag_more"] = int(np.sum(records["tag"][valid, 0] > records["tag"][valid, 1]))
        terms["source_cell_abs_ec"] = float(abs(records["concentration"][valid] -
                                                 records["control"][valid, 1]).mean())
        terms["node_cell_abs_ec"] = float(abs(records["control"][valid, 0] -
                                               records["control"][valid, 1]).mean())
    return data


def summary(rows):
    """Compare the same station, time, lead and operator under each source."""
    groups = defaultdict(list)
    for x in rows:
        groups["all"].append(x)
        groups["TPP" if x["site"] == "TPP" else "outside"].append(x)
        if x["cohort"] == "reserved":
            groups["reserved"].append(x)
        if x["qual"] is not None:
            groups["common_qual"].append(x)
        if x["hold"] is not None:
            groups["common_hold"].append(x)
    result = {}
    for name, use in groups.items():
        stats = result[name] = {}
        for loc in LOCATIONS:
            subset = [x for x in use if x["location"] == loc]
            if not subset:
                continue
            locstats = stats[loc] = dict(cases=len(subset), sites=len({x["site"] for x in subset}),
                                         readings=sum(x["readings"] for x in subset))
            control = np.array([x["control"] for x in subset])
            for a in SALT:
                values = np.array([x[a] for x in subset])
                diff = values - control
                out = locstats[a] = dict(rms=float(values.mean()), wins=int(np.sum(diff < 0)),
                                         changed_above_001=int(np.sum(abs(diff) > .01)),
                                         losses_above_5pc=int(np.sum(values > 1.05 * control)),
                                         variation=float(np.mean([x[a + "_var"] for x in subset])),
                                         sustained=float(np.mean([x[a + "_low"] for x in subset])),
                                         bias=float(np.mean([x[a + "_bias"] for x in subset])))
                for ref in ("qual", "hold"):
                    if not all(x[ref] is not None for x in subset):
                        continue
                    y = np.array([x[ref] for x in subset])
                    out[ref] = dict(rms=float(y.mean()), wins=int(np.sum(values < y)),
                                    wins_5=int(np.sum(values < .95 * y)), losses_5=int(np.sum(values > 1.05 * y)))
    return result


def evaluate(archive, folder, package, out):
    receipt = read(folder / "terminal-lock.json")
    prior = read(HERE / "terminal-lock.json")
    # Reproductions get a different creation time. Bind every result and input.
    require(all(receipt[k] == prior[k] for k in ("runs", "dependencies")), "failed replay lock")
    for p in (HERE / "terminal.py", STATIONS, SAMPLING / "seal.py", SAMPLING / "sealed.json"):
        require(digest(p) == receipt["dependencies"][p.name], "changed source")
    source_mapping = read(STATIONS)["mapping"]
    reference = paired_reference(package)
    refnames = read(REFERENCE / "plan.json")["stations"]
    rows, hydraulic = [], {}
    for key in CASES:
        meta = receipt["runs"][key]
        file = folder / (key + ".npz")
        require(digest(file) == meta["sha256"], "changed replay")
        with np.load(file) as z:
            fc = {k: z[k] for k in z.files}
        hydraulic[key] = direction(fc, meta)
        names, obs, hold = readings(archive, key, fc, source_mapping, meta["issue"])
        np.testing.assert_array_equal(fc["times"], np.arange(meta["issue"] + 900, meta["end"] + 1, 900))
        qual = np.full(obs.shape, np.nan)
        if key in reference:
            ref = reference[key]
            which = [names.index(n) for n in refnames]
            np.testing.assert_array_equal(ref["times"], fc["times"])
            np.testing.assert_array_equal(ref["observed"], obs[:, which])
            qual[:, which] = ref["raw_qual"]
        for j, site in enumerate(fc["sites"]):
            item = source_mapping[site]
            if not item["eligible"] or max(item[side].get("assignment_m", np.inf)
                                           for side in ("model", "reference")) > 300:
                continue
            valid = np.isfinite(obs[:, j])
            ids = np.flatnonzero(valid)
            hours = len(set(ids // 4))
            expected = len(fc["times"]) // 4
            if len(ids) < 24 or hours < .8 * expected:
                continue
            y = obs[valid, j]
            dsm = qual[valid, j]
            for location in LOCATIONS:
                if location == "node" and site != "TPP":
                    continue
                row = dict(case=key, site=str(site), cohort=item["cohort"], location=location,
                           hours=hours, expected=expected, readings=len(ids))
                for arm in SALT:
                    p = fc[arm][2::3, 0] if location == "node" else fc[arm + "_" + location][:, j]
                    require(np.isfinite(p).all() and p.min() >= -1e-6, "missing source response")
                    part = components(p[valid] - y, ids)
                    row.update({arm: part["rms"], arm + "_var": part["variation"],
                                arm + "_low": part["sustained"], arm + "_bias": part["bias"]})
                row["qual"] = components(dsm - y, ids)["rms"] if np.isfinite(dsm).all() else None
                row["hold"] = components(hold[j] - y, ids)["rms"] if np.isfinite(hold[j]) else None
                rows.append(row)
    results = summary(rows)
    old = read(SAMPLING / "results.json")
    for earlier, tag in (("verified", "all"), ("paired_qual", "common_qual"), ("reserved", "reserved")):
        for loc in LOCATIONS[1:]:
            prior = old[earlier]["full"][loc]
            point = results[tag][loc]
            require(prior["n"] == point["cases"] and prior["observations"] == point["readings"] and
                    abs(prior["rms"] - point["control"]["rms"]) < 1e-8, "changed control " + loc)
    out.mkdir(exist_ok=False)
    with (out / "source-errors.csv").open("x", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    write(out / "water.json", hydraulic)
    write(out / "summary.json", results)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("archive", "folder", "package", "out"):
        parser.add_argument(name, type=Path)
    args = parser.parse_args()
    evaluate(args.archive, args.folder, args.package, args.out)
