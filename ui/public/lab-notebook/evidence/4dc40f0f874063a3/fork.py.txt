"""Require common flow observations and the reference trial before attribution."""
import csv
import hashlib
import io
import json
import zipfile
from pathlib import Path

import numpy as np

from junction import stats

HERE = Path(__file__).resolve().parent
TRIALS = HERE.parent / "scorecard_20261225/thirtyfirst/water-trials.zip"


def evaluate():
    out = {"sha256": {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in (
        Path(__file__), TRIALS, HERE/"extract.json", HERE/"dec02.npz", HERE/"dec20.npz")}}
    for key in ("dec02", "dec20"):
        with zipfile.ZipFile(TRIALS) as z:
            rows = list(csv.DictReader(io.StringIO(z.read(key+".csv").decode())))
        values = {}
        for site in ("FPT","SUT","SSS","SDC"):
            values[site] = {
                int(r["time"]): [float(r[k]) for k in ("observation","base","dsm2")]
                for r in rows if r["field"] == "flow" and r["site"] == site}
        result = out[key] = {"flow_counts": {s: len(v) for s,v in values.items()}}
        level = [r for r in rows if r["field"]=="level" and r["site"]=="FPT"]
        result["freeport_levels"] = len(level)
        sites = ["SUT","SSS","SDC"]
        t = np.array(sorted(set.intersection(*(set(values[s]) for s in sites))))
        obs, base, dsm = np.array([[values[s][i] for i in t] for s in sites]).sum(0).T
        complete = np.flatnonzero(t[100:] - t[:-100] == 25*3600)
        weights = np.ones(101)/100
        weights[[0,-1]] *= 0.5
        for name, z in (("base",base), ("dsm2",dsm)):
            err = z - obs
            result[name] = {
                "sum": stats(err),
                "complete_25h": stats(np.convolve(err,weights,"valid")[complete]),
            }
        with np.load(HERE/(key+".npz"), allow_pickle=False) as a:
            if "fork_time" in a:
                result["control_mismatch"] = {}
                for site,c in zip(sites,(379,383,421)):
                    pairs = values[site]
                    clock = sorted(pairs)
                    k = np.searchsorted(a["fork_time"], clock)
                    assert np.array_equal(a["fork_time"][k], clock)
                    ref = np.array([pairs[u][1] for u in clock])
                    q = a["q"+str(c)][k].astype(float)
                    result["control_mismatch"][site] = stats(q.mean(axis=1)-ref)
            else:
                result["excluded"] = json.loads((HERE/"extract.json").read_bytes())[key]
        assert not values["FPT"], "Now verify current inflow references and control before attribution"
        result["reach_attribution"] = "unavailable"
    return out


if __name__ == "__main__":
    print(json.dumps(evaluate(),indent=2,allow_nan=False))
