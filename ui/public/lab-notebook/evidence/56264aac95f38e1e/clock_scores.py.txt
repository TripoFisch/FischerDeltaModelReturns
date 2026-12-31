"""Report how much squared error arises when the fresh side disappears."""
from contextlib import closing
import gzip
import json
from pathlib import Path
import sys

import numpy as np

from clocks import TEST, LATER, controls
from grid import check, db, digest, iso, save
from sensitivity import observations, scores, tracks


def assess(base, dest):
    baseline, prior = controls(dest)
    receipt = json.loads((dest/"clocks.json").read_bytes())
    path = dest/"slow.jsonl.gz"
    check(receipt["parent"] == prior["digest"] and receipt["digest"] == digest(path), "late record")
    with gzip.open(path) as stream:
        series = {(r["kind"], r["site"], r["start"]):r for r in map(json.loads, stream)}
    check(len(series) == len(baseline), "forecast count")
    for (_, i, start), item in series.items():
        check(np.array_equal(np.array(item["pred"])[:, :len(TEST)], baseline[i, start]["pred"]),
              "control changed")
    sensors = json.loads((dest/"receipt.json").read_bytes())["stations"]
    chosen = ("graph", "phase", "background_50", *LATER[len(TEST):])
    keep = [LATER.index(m) for m in chosen]
    report = dict(digest=receipt["digest"], methods=LATER, decomposition=chosen, antioch={})
    with closing(db(base/"mesh-history/store/fdmr.sqlite")) as conn:
        report["salinity"] = scores(series, sensors, conn, "salinity", LATER)
        spec, = [s for s in sensors if s["id"] == "ANH"]
        cases = {t:r for (_, i, t), r in series.items() if i == spec["index"]}
        used = set()
        for start, band, times, y, x in tracks(cases, *observations(conn, spec, "salinity"), methods=LATER):
            unique = np.isfinite(y) & np.array([k not in used for k in times])
            used.update(times[unique])
            record = report["antioch"].setdefault(iso(start), dict(
                strict=cases[start]["delta"][0], slow=cases[start]["slow_supply"],
                n=0, squared_error=np.zeros(len(keep))))
            record["n"] += int(unique.sum())
            record["squared_error"] += ((x[unique][:, keep]-y[unique, None])**2).sum(0)
        for record in report["antioch"].values():
            record["squared_error"] = record["squared_error"].round(6).tolist()
        sse = np.sum([v["squared_error"] for v in report["antioch"].values()], axis=0)
        target = report["salinity"]["sites"]["ANH"]["value"]
        check(len(used) == target["n"] and np.max(np.abs(
              np.sqrt(sse / len(used))-np.array(target["rmse"])[keep])) < 1.e-6, "support accounting")
    return report


if __name__ == "__main__":
    root, private = map(Path, sys.argv[1:3])
    result = assess(root, private)
    save(private/"clock_scores.json", result)
    print(result["salinity"]["unique"]["value"]["rmse"][-4:])
