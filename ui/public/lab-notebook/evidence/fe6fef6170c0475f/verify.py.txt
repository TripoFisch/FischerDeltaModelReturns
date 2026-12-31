"""Read the verified private locks. Score only elapsed periods and matching instruments."""
from datetime import datetime
import json
from pathlib import Path
import sys
import time

import numpy as np

from flowpack import pair
from seal import (P, ISSUE, CUTOFF, STEP, TEST, RULES, PRESSURE, check, digest, query,
                  route, sensor_names, stamp, store)


AUTHORITY = {
    "pressure-0600": "4fe3db5b8ecd1a8efe5bede3b43ffb5eef69e0c4717f0fc9a9a220f190e2d699",
    "currents-0600": "44fe1d0e5baadb6c9050dd50874c928f0a265c54fe36ba2681bb096c1d8ee93b",
}
DAY = 86400


def restore(folder, name):
    receipt = P/(name+".receipt.json")
    check(digest(receipt) == AUTHORITY[name], "unexpected receipt")
    meta = json.loads(receipt.read_bytes())
    check(CUTOFF <= datetime.fromisoformat(meta["sealed"]).timestamp() < ISSUE, "seal clock")
    check(meta["start"] == stamp(ISSUE) and meta["cutoff"] == stamp(CUTOFF), "issue changed")
    path = folder/(name+".npz")
    check(meta["filename"] == path.name and digest(path) == meta["sha256"], "damaged forecast")
    with np.load(path, allow_pickle=False) as lock:
        check(set(lock.files) == set(meta["shape"]), "inventory changed")
        fields = {}
        for key in lock.files:
            data = lock[key]
            check(list(data.shape) == meta["shape"][key] and np.isfinite(data).all(), "bad field")
            fields[key] = data
    check(np.array_equal(fields["t"], np.arange(ISSUE+meta["step"], TEST[-1]+1, meta["step"])),
          "clock changed")
    return meta, fields


def days_elapsed(asof):
    check(asof <= time.time(), "cannot verify in the future")
    # A two-hour observation vector can use bracketing six-minute readings.
    days = min(14, int((asof-ISSUE-180)//DAY))
    check(days >= 1, "no complete day available")
    return days


def score(estimate, truth, names, days, *, early=None):
    """Each row is a scalar or a vector represented as a complex number."""
    count = len(truth)//14
    check(len(truth) == count*14 and estimate.shape == (len(truth), len(names)), "bad dimensions")
    good = np.isfinite(truth) & np.isfinite(estimate).all(1)
    offset = np.arange(len(truth))

    def result(selection, permit):
        keep = selection & good
        n = int(keep.sum())
        expected = int(selection.sum())
        record = dict(n=n, expected=expected)
        if permit and expected and n >= .7*expected:
            rmse = np.sqrt((abs(estimate[keep]-truth[keep, None])**2).mean(0))
            record["rmse"] = {name:float(value) for name, value in zip(names, rmse)}
        return record
    panel = [result(offset//count == d, True) for d in range(days)]
    full = days == 14 and all("rmse" in day for day in panel)
    output = dict(days=panel, horizon=result(offset < 14*count, full)) if days == 14 else dict(days=panel)
    if early is not None:
        for key, selected in (("source_period", early), ("extension_period", ~early)):
            if selected.any() and offset[selected].max() < days*count:
                output[key] = result(selected, True)
    return output


def stations(source, meta, data, asof, days):
    truth = {}
    scores = {}
    receipts = {}
    db = store(source)
    try:
        for site, suffix in sensor_names():
            key = site+suffix
            values, _, info = query(db, site, suffix, ISSUE+STEP, TEST[-1], asof)
            truth[key] = values
            receipts[key] = info
            if "g_"+key not in data:
                scores[key] = dict(omitted=meta["sites"][key]["omitted"])
                continue
            fields = data["g_"+key]
            ec = np.column_stack([fields[..., 0], data["weighted_"+key]])
            scores[key] = dict(ec=score(ec, values[:, 0], RULES+("weighted",), days),
                               temperature=score(fields[..., 1], values[:, 1], RULES, days))
    finally:
        db.close()
    gradients = {}
    for label, item in meta["gradients"].items():
        if "omitted" in item:
            gradients[label] = dict(omitted=item["omitted"])
            continue
        control = route(truth, item["sea"], item["inland"])
        control[~np.isfinite(control).all(1)] = np.nan
        gradients[label] = {
            tag:score(data["p_"+label][:, :, i], control[:, i], PRESSURE, days)
            for i, tag in enumerate(("upper", "lower"))}
    return dict(stations=scores, pressure=gradients, sources=receipts)


def same_deployment(reference, current):
    if reference["deployment"] != current["deployment"]:
        return False
    bins = {v["num"]:v for v in current["bins"]}
    return all(bins.get(v["num"]) == v for v in reference["bins"])


def meters(folder, meta, data, asof, days):
    output = {}
    times = data["t"]
    early = times <= int(datetime.fromisoformat(meta["model"]["native_through"]).timestamp())
    for name, specification in meta["meters"].items():
        if not (folder/(name+".json")).is_file():
            output[name] = dict(omitted="missing deployment")
            continue
        sample, snapshot = pair(folder, name, times)
        if not same_deployment(specification, snapshot):
            output[name] = dict(omitted="changed deployment")
            continue
        bins = [int(c["num"])-1 for c in specification["bins"]]
        truth = sample[:, bins, 0] + 1j*sample[:, bins, 1]
        truth[times+180 > asof] = np.nan
        forecast = 100.*data[name]
        labels = specification["methods"]
        primary = score(forecast[:, :, 0], truth[:, 0], labels, days, early=early)
        report = dict(primary=primary, sources=snapshot["sources"],
                      metadata_sha256=digest(folder/(name+".json")))
        if len(bins) == 3:
            report["contrast"] = score(
                forecast[:, :, 1]-forecast[:, :, 2], truth[:, 1]-truth[:, 2],
                labels, days, early=early)
        output[name] = report
    return output


def evaluate(folder, source, ports, asof):
    days = days_elapsed(asof)
    note, data = restore(folder, "pressure-0600")
    info, velocity = restore(folder, "currents-0600")
    check(note["sha256"] == info["sensor_digest"], "pressure mismatch")
    scores = stations(source, note, data, asof, days)
    scores.update(days=days, asof=stamp(asof), instrument_cm_s=meters(ports, info, velocity, asof, days),
                  receipts=AUTHORITY)
    return scores


if __name__ == "__main__":
    folder, source, ports, dest = map(Path, sys.argv[1:5])
    result = evaluate(folder, source, ports, int(time.time()))
    with dest.open("x") as f:
        json.dump(result, f, allow_nan=False)
        f.write("\n")
