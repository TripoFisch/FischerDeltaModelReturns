"""Read only the digest-checked original conductivity target arrays after sealing."""
from __future__ import annotations

import argparse
import csv
from pathlib import Path
import time

import numpy as np

from ec_replay import HERE, sf


def score_pair(key, label, held, control, pressure, measured):
    good = np.flatnonzero(np.isfinite(measured))
    hours = len(np.unique(good//4))
    result = dict(case=key, site=label, held=held, readings=len(good), hours=hours,
                  expected=len(measured)//4, supported=hours >= .8*(len(measured)//4) and len(good) >= 24)
    if result["supported"]:
        for method, trace in (("control", control), ("direct", pressure)):
            delta = trace[good] - measured[good]
            result[method] = float(np.sqrt(np.mean(delta**2)))
            result[method+"_centred"] = float(np.std(delta))
            result[method+"_bias"] = float(np.mean(delta))
        result["change"] = result["direct"] - result["control"]
        if result["control"] > 0:
            result["gain_pct"] = -100 * result["change"]/result["control"]
        result["difference_rms"] = float(np.sqrt(np.mean((control[good]-pressure[good])**2)))
        result["peak_difference"] = float(abs(control[good]-pressure[good]).max())
    return result


def paired(inputs, folder, issue):
    spec = sf.read(sf.checked(inputs, issue["case"], "-warm.json"))
    file = sf.checked(inputs, issue["case"], "-truth.npz")
    control = folder / issue["case"] / "concentrations.npz"
    sf.require(sf.digest(file) == spec["truth"] and sf.digest(control) == issue["estimates"], "time series receipt")
    with np.load(control) as record:
        predictions = dict(record)
    with np.load(file) as raw:
        t, truth = raw["time"], raw["values"]
    sf.require(truth.shape == (len(t), len(issue["stations"])) and np.all(np.diff(t) > 0), "target shape")
    clock = predictions["time"]
    np.testing.assert_array_equal(clock, np.arange(spec["origin"]+900, spec["end"]+1, 900))
    select = np.searchsorted(t, clock)
    np.testing.assert_array_equal(t[select], clock)
    return [score_pair(issue["case"], k, k in issue["held"], predictions["control"][:, j],
                       predictions["direct"][:, j], truth[select, j]) for j, k in enumerate(issue["stations"])]


def group(rows):
    supported = [r for r in rows if r["supported"]]
    out = dict(pairs=len(supported), eligible=len(rows), count=sum(r["readings"] for r in supported))
    if not supported:
        return out
    baseline = np.array([r["control"] for r in supported])
    candidate = np.array([r["direct"] for r in supported])
    out.update(control=float(baseline.mean()), direct=float(candidate.mean()),
               gain_pct=float(100*(1-candidate.mean()/baseline.mean())) if baseline.sum() > 0 else None,
               better=int((candidate < baseline).sum()), wins5=int((candidate < .95*baseline).sum()),
               losses5=int((candidate > 1.05*baseline).sum()),
               control_shape=float(np.mean([r["control_centred"] for r in supported])),
               direct_shape=float(np.mean([r["direct_centred"] for r in supported])),
               worst_increase=float((candidate-baseline).max()),
               median_delta=float(np.median(candidate-baseline)))
    return out


def evaluate(inputs, folder, out):
    proof = sf.read(HERE/"ec-lock.json")
    sf.require(proof == sf.read(folder/"ec-lock.json") and time.time() > proof["sealed"], "prior seal")
    cases = proof["cases"]
    sf.require(all(e["script"] == sf.digest(HERE/"ec_replay.py") for e in cases.values()), "algorithm")
    rows = []
    for key in sf.CASES:
        rows.extend(paired(inputs, folder, cases[key]))
    summary = {}
    for cohort, match in (("all", lambda r: True), ("held", lambda r: r["held"]), ("other", lambda r: not r["held"])):
        data = [r for r in rows if match(r)]
        by_site = {s: group([r for r in data if r["site"] == s]) for s in sorted({r["site"] for r in data})}
        by_case = {k: group([r for r in data if r["case"] == k]) for k in sf.CASES}
        outcome = summary[cohort] = dict(together=group(data), sites=by_site, starts=by_case)
        for axis, scores in (("equal_site", by_site), ("equal_start", by_case)):
            outcome[axis] = {arm: float(np.mean([r[arm] for r in scores.values() if r["pairs"]]))
                             for arm in ("control", "direct")}
        outcome["warnings"] = [s for s, m in by_site.items() if m["pairs"] and m["losses5"] >= 2]
    out.mkdir(exist_ok=False)
    sf.write(out/"quality.json", dict(summary=summary, forecasts=sf.digest(HERE/"ec-lock.json")))
    columns = list(dict.fromkeys(k for row in rows for k in row))
    with (out/"conductivity.csv").open("x", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=columns, lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("inputs", "folder", "out"):
        p.add_argument(name, type=Path)
    evaluate(**vars(p.parse_args()))
