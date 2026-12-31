"""Recheck the common controls and score the three joined hypotheses."""
from contextlib import closing
import gzip
import json
from pathlib import Path
import sys

import numpy as np

from coupled import ALL, TEST
from grid import check, db, digest, save
from sensitivity import libraries, scores


def compare(base, dest):
    controls, receipt, recovered = libraries(dest)
    header = json.loads((dest/"coupled.json").read_bytes())
    path = dest/"combined.jsonl.gz"
    check(header["digest"] == digest(path) and header["parent"] == recovered["digest"], "tampering")
    series, transfer = {}, {}
    n = len(receipt["nodes"])
    gauges = header["geometry"]["stations"]
    with gzip.open(path) as stream:
        for item in map(json.loads, stream):
            i = item["site"]
            key = item["kind"], i, item["start"]
            check(key not in series and i not in item["indices_joined"], "duplicate or self")
            check(np.array_equal(np.array(item["pred"])[:, :len(ALL)],
                                 controls["recovered"][key]["pred"]), "controls")
            series[key] = item
            weights = np.zeros(len(gauges)+n)
            weights[item["indices_joined"]] = item["weights_joined"]
            check(abs(weights[n:].sum()-item["delta"][0]) < 1.e-8, "wrong freshwater share")
            transfer.setdefault(i, []).append((item["delta"], weights[n:]))
    check(len(series) == sum(k[0] == "salinity" for k in controls["recovered"]), "missing")
    report = dict(digest=header["digest"], methods=TEST, influence={})
    for station in receipt["stations"]:
        delta, w = map(np.stack, zip(*transfer[station["index"]]))
        report["influence"][station["id"]] = dict(
            mean=delta.mean(axis=0).round(6).tolist(), minimum=delta.min(axis=0).round(6).tolist(),
            maximum=delta.max(axis=0).round(6).tolist(),
            sites={g["site"]:float(round(k, 8)) for k, g in zip(w.mean(axis=0), gauges)})
    with closing(db(base/"mesh-history/store/fdmr.sqlite")) as conn:
        report["salinity"] = scores(series, receipt["stations"], conn, "salinity", TEST)
    return report


if __name__ == "__main__":
    root, private = map(Path, sys.argv[1:3])
    result = compare(root, private)
    save(private/"comparison.json", result)
    print(result["salinity"]["unique"]["value"]["rmse"])
