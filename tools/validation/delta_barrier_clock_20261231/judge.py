"""Report observed tide propagation and the registered single-input bounds."""
from __future__ import annotations

import argparse
import csv
from pathlib import Path
import sys

import numpy as np

from timing import HERE, PHASE, sf
from incoming import CODES, levels
from lineage import lineage
import rerun
from tidefit import fit, support, wrap
sys.path.insert(0, str(sf.SUGAR))
from versus import records, observations


def metric(case, station, method, observed, prediction, extra=None):
    valid = np.isfinite(observed) & np.isfinite(prediction)
    if extra is not None:
        valid &= extra
    ids = np.flatnonzero(valid)
    row = dict(case=case, station=station, method=method, **support(ids, len(valid)))
    if not row["qualified"]:
        return row
    delta = prediction[ids] - observed[ids]
    row.update(rms=float(np.sqrt(np.mean(delta**2))), bias=float(np.mean(delta)), centred=float(np.std(delta)))
    out = fit(ids, dict(field=observed, modeled=prediction), 10 if station == "flow" else .1)
    if out["status"] == "ok":
        field, test = out["estimates"].values()
        row.update(m2_min=test["error_min"], amplitude_ratio=test["amplitude"] / field["amplitude"])
    return row


def half_tide(obs, test):
    # Each centered derivative requires 15-minute readings on both sides.
    # Exclude flat extrema. The observed elevation defines both masks.
    change = np.full(len(obs), np.nan)
    change[1:-1] = obs[2:] - obs[:-2]
    result = {}
    for name, direction in (("rising", change > 0), ("falling", change < 0)):
        keep = np.isfinite(obs) & direction
        delta = test[keep] - obs[keep]
        if len(delta) > 24:
            result[name] = dict(n=len(delta), rms=float(np.sqrt(np.mean(delta**2))), bias=float(np.mean(delta)))
    return result


def check_inputs(case, previous, stage, root):
    lock = sf.read(PHASE / "levels-lock.json")
    m = lock["runs"][case]
    path = stage / case / "levels.npz"
    sf.require(m["sha256"] == sf.digest(path), "prior stages")
    with np.load(path) as z:
        prior = dict(z)
    _, water = records(previous, case)
    meta, data, y = rerun.targets(root, case)
    np.testing.assert_array_equal(data["time"], prior["times"])
    np.testing.assert_array_equal(data["time"], water["sturgeon"]["time"])
    panel = {"MRZ": {"forcing": data["MRZ_dss"]}}
    qc = {}
    field = {}
    for site in (*CODES, *levels.GAUGES):
        if site in CODES:
            folder, registry = root / "inputs", sf.read(HERE / "tidal-sources.json")
            if site != "MRZ":
                panel[site] = dict(dsm2=data[site+"_dsm2"])
        else:
            folder, registry = stage / "readings", sf.read(PHASE / "level-sources.json")
            panel[site] = {k: prior[site+"_"+k] for k in ("sturgeon", "dsm2")}
        observed, _, qc[site] = levels.field(previous, folder, registry, case, site, m)
        field[site] = observed
    np.testing.assert_array_equal(field["MRZ"], y)
    field["flow"] = observations(previous / "observations", case, m)[20][0]
    panel["flow"] = dict(sturgeon=water["sturgeon"]["flow"]/sf.FOOT**3, dsm2=water["dsm2"]["flow"])
    return meta, data, field, panel, qc


def evaluate(store, previous, stage, root, out):
    rows, study = [], dict(sources={}, arms={}, quality={}, halves={}, removed={})
    sf.require(sf.digest(HERE / "timing.py") == sf.read(HERE / "forcing-lock.json")["software"], "timing source")
    for k in ("forcing-lock", "tidal-sources"):
        study["sources"][k] = sf.digest(HERE / (k + ".json"))
    for case in sf.CASES:
        meta, data, field, panel, qc = check_inputs(case, previous, stage, root)
        study["quality"][case] = qc
        study["removed"][case] = meta["effects"]
        if case == "nov19":
            study["lineage"] = lineage(store, meta, data)
        for arm, (key, _, _) in rerun.ARMS.items():
            if key != case:
                continue
            folder = root / "replays" / arm
            proof = sf.read(folder / "record.json")
            sf.require(proof["case"] == key and proof["arm"] == arm and
                       proof["software"] == sf.digest(HERE / "rerun.py") and
                       proof["controls"] == sf.digest(PHASE / "levels-lock.json") and
                       proof["trial"] == sf.digest(folder / "trial.npz"), "arm receipt")
            study["arms"][arm] = proof
            with np.load(folder / "trial.npz") as z:
                np.testing.assert_array_equal(z["times"], data["time"])
                before = data["time"] < proof["change"]["start"]
                for site in (*levels.GAUGES, "flow"):
                    panel[site][arm] = z[site]
                    np.testing.assert_allclose(z[site][before], panel[site]["sturgeon"][before], atol=1e-6, rtol=0)
        halves = study["halves"][case] = {}
        for site, signals in panel.items():
            halves[site] = {}
            for method, x in signals.items():
                row = metric(case, site, method, field[site], x)
                common = np.isfinite(field[site]) & np.isfinite(field["MRZ"])
                bound = metric(case, "MRZ", "forcing", field["MRZ"], data["MRZ_dss"], common)
                pair = metric(case, site, method, field[site], x, common)
                if "m2_min" in pair and "m2_min" in bound and method != "tide":
                    row.update(shared=pair["n"], source_min=bound["m2_min"],
                               excess_min=wrap(pair["m2_min"] - bound["m2_min"]))
                if site != "flow":
                    halves[site][method] = half_tide(field[site], x)
                rows.append(row)
    out.mkdir(exist_ok=False)
    columns = list(dict.fromkeys(k for row in rows for k in row))
    with (out / "timing.csv").open("x", newline="") as f:
        table = csv.DictWriter(f, fieldnames=columns, lineterminator="\n")
        table.writeheader()
        table.writerows(rows)
    sf.write(out / "study.json", study)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("store", "previous", "stage", "root", "out"):
        p.add_argument(name, type=Path)
    evaluate(**vars(p.parse_args()))
