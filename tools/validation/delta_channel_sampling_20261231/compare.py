"""Compare the six locked reconstructions against exact-time observations."""
from __future__ import annotations

import argparse
from collections import defaultdict
import csv
import hashlib
from io import BytesIO
import json
from pathlib import Path
import tarfile

import numpy as np

from seal import ARMS, CASES, HERE, STATIONS, V, checked, digest, read, require, write

REFERENCE = V / "salinity_matched_reference"
QUAL = {"oct03": "oct03", "oct18": "reserved_oct18", "nov02": "nov02"}
DIGEST = "b8af170a356871491c1a32869fed6d70240c8eabc2262ed41785266198a8253c"
MANIFEST = "ba6a3d45769870e54bde48b8a6b4accc971be631803d1089169caeee9924f874"
BANDS = {"full": (0, 336), "week1": (0, 168), "week2": (168, 336)}


def paired_reference(base):
    """Verify the full common 53-file package and the raw matched QUAL records."""
    meta = read(base / "materialization.json")
    require(meta["package_manifest_sha256"] == MANIFEST and len(meta["files"]) == 53, "package")
    archive = REFERENCE / "matched-evidence.tar.gz"
    require(digest(archive) == DIGEST, "reference archive")
    records = {}
    with tarfile.open(archive) as tar:
        declared = json.load(tar.extractfile("matched/declaration.json"))["sha256"]
        for rel, spec in meta["files"].items():
            f = base / rel
            require(f.resolve().is_relative_to(base.resolve()) and f.stat().st_size == spec["bytes"], "dependency")
            original = "/srv/fdmr-compute/salinity/frozen-20261204/" + rel
            require(digest(f) == spec["sha256"] == declared[original], "changed dependency")
        for key, ident in QUAL.items():
            entry = json.load(tar.extractfile("matched/" + ident + ".json"))
            buf = tar.extractfile("matched/" + ident + ".npz").read()
            require(hashlib.sha256(buf).hexdigest() == entry["trace_sha256"], "QUAL trace")
            with np.load(BytesIO(buf)) as rec:
                records[key] = {k: rec[k] for k in ("times", "observed", "raw_qual")}
    return records


def readings(archive, case, forecast, mapping, issue):
    """Check against the earlier published observation set as well as the raw clock."""
    meta = read(checked(archive, case, "-warm.json"))
    names = [mapping[s]["name"] for s in forecast["sites"]]
    require(names == meta["names"] and issue == meta["origin"], "station order")
    if case in QUAL:
        require(meta["package"] == MANIFEST, "different forcing package")
    times = forecast["times"]
    file = checked(archive, case, "-truth.npz")
    require(digest(file) == meta["truth"], "observation digest")
    with np.load(file) as z:
        t, y = z["time"], z["values"]
    require(np.all(np.diff(t) > 0) and y.shape == (len(t), len(names)), "observation axis")
    ix = np.searchsorted(t, times)
    np.testing.assert_array_equal(t[ix], times)
    obs = y[ix]
    hold = np.full(len(names), np.nan)
    for j, series in enumerate(y.T):
        prior = series[np.isfinite(series) & (t >= issue - 21600) & (t <= issue)]
        if len(prior):
            hold[j] = prior[-1]
    with np.load(V / "bay_franks_20261228" / (case + "-observed.npz")) as old:
        aliases = old["names"].tolist()
        cols = [aliases.index(n if n in aliases else site) for n, site in zip(names, forecast["sites"], strict=True)]
        require(len(set(cols)) == len(names), "duplicate station alias")
        np.testing.assert_array_equal(old["t"], times)
        np.testing.assert_array_equal(old["actual"][:, cols], obs)
        np.testing.assert_array_equal(old["hold"][cols], hold)
    return names, obs, hold


def components(err, indices):
    """The aggregate of 25-hour means plus the deviations recovers the exact MSE."""
    block = indices // 100
    mean = np.bincount(block, weights=err) / np.maximum(1, np.bincount(block))
    low = mean[block]
    rms, sustained, within = [float(np.sqrt(np.mean(x**2))) for x in (err, low, err - low)]
    if not np.isclose(rms**2, sustained**2 + within**2, atol=1e-9, rtol=1e-10):
        raise ArithmeticError("variance decomposition")
    return dict(rms=rms, sustained=sustained, variation=within, bias=float(err.mean()))


def score(archive, locked, package):
    receipt = read(locked / "sealed.json")
    for name, sha in receipt["dependencies"].items():
        path = {"receipt.json": STATIONS, "case-inputs.json": V / "bay_channels_20261229" / name}.get(
            name, HERE / name)
        require(digest(path) == sha, "changed dependency " + name)
    mapping = read(STATIONS)["mapping"]
    reference = paired_reference(package)
    qual_names = read(REFERENCE / "plan.json")["stations"]
    rows = []
    for key in CASES:
        meta = receipt["runs"][key]
        path = locked / (key + ".npz")
        require(meta["sha256"] == digest(path), "changed forecast")
        with np.load(path) as f:
            fc = {k: f[k] for k in f.files}
        names, obs, hold = readings(archive, key, fc, mapping, meta["issue"])
        qual = np.full(obs.shape, np.nan)
        if key in reference:
            ref = reference[key]
            cols = [names.index(n) for n in qual_names]
            np.testing.assert_array_equal(ref["times"], fc["times"])
            np.testing.assert_array_equal(ref["observed"], obs[:, cols])
            qual[:, cols] = ref["raw_qual"]
        fc["persistence"] = np.broadcast_to(hold, obs.shape)
        fc["qual"] = qual
        h = (fc["times"] - meta["issue"]) / 3600.
        for j, site in enumerate(fc["sites"]):
            link = mapping[site]
            assignment = max(link[side].get("assignment_m", np.inf) for side in ("model", "reference"))
            registered = link["eligible"] and assignment <= 300
            cohort = link["cohort"]
            for band, (first, last) in BANDS.items():
                requested = (h > first) & (h <= last)
                valid = requested & np.isfinite(obs[:, j])
                if valid.sum() < 24:
                    continue
                ids = np.flatnonzero(valid)
                hours = len(set(ids // 4))
                expected = int(requested.sum()) // 4
                for arm in (*ARMS, "persistence", "qual"):
                    pred = fc[arm][valid, j]
                    if not np.isfinite(pred).all():
                        continue
                    require((pred >= -.0001).all(), "invalid prediction")
                    err = pred - obs[valid, j]
                    rows.append(dict(case=key, site=str(site), channel=link["channel"], cohort=cohort,
                                     registered=registered, band=band, arm=arm, n=len(ids), hours=hours,
                                     expected=expected, covered=hours >= .8 * expected, **components(err, ids)))
    return rows


def summarize(rows):
    """One vote per station-start. Each contrast uses its own common rows."""
    out = {}
    for band in BANDS:
        by = defaultdict(dict)
        for r in rows:
            if r["band"] == band:
                by[(r["case"], r["site"])][r["arm"]] = r
        groups = defaultdict(list)
        for (key, site), records in by.items():
            info = records["channel"]
            groups["all_24"].append(records)
            if not info["registered"] or not info["covered"]:
                continue
            cohort = info["cohort"]
            groups[cohort].append(records)
            groups["verified"].append(records)
            if cohort == "absent":
                groups["early" if key in CASES[:2] else "late"].append(records)
            if "qual" in records:
                groups["paired_qual"].append(records)
        for role, entries in groups.items():
            target = out.setdefault(role, {}).setdefault(band, {})
            for arm in (*ARMS, "persistence", "qual"):
                pair = [e for e in entries if arm in e]
                if not pair:
                    continue
                def vector(a):
                    return np.array([[e[a][k] for k in ("rms", "variation", "sustained", "bias")] for e in pair])
                x, b = vector(arm), vector("channel")
                result = dict(n=len(pair), sites=len({e[arm]["site"] for e in pair}),
                              observations=sum(e[arm]["n"] for e in pair), rms=float(x[:, 0].mean()),
                              variation=float(x[:, 1].mean()), sustained=float(x[:, 2].mean()),
                              bias=float(x[:, 3].mean()), channel=float(b[:, 0].mean()),
                              wins=int(np.sum(x[:, 0] < b[:, 0])), worse_5=int(np.sum(x[:, 0] > 1.05 * b[:, 0])))
                for comparator in ("qual", "persistence"):
                    overlaps = [(e[arm]["rms"], e[comparator]["rms"]) for e in pair if comparator in e]
                    if overlaps:
                        a, c = np.array(overlaps).T
                        result[comparator] = dict(n=len(a), rms=float(a.mean()), reference=float(c.mean()),
                                                  wins=int(np.sum(a < c)))
                target[arm] = result
    return out


def report(archive, locked, package, output):
    rows = score(archive, locked, package)
    summary = summarize(rows)
    output.mkdir(exist_ok=False)
    write(output / "results.json", summary)
    with (output / "station-errors.csv").open("x", newline="") as f:
        table = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n")
        table.writeheader()
        for row in rows:
            table.writerow({k: (round(v, 6) if isinstance(v, float) else v) for k, v in row.items()})
    print(json.dumps(summary["absent"]["full"], indent=2, sort_keys=True))


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    for arg in ("archive", "locked", "package", "output"):
        p.add_argument(arg, type=Path)
    report(**vars(p.parse_args()))
