"""Read the private paired predictions and accept only elapsed PORTS bins."""
import gzip
import json
from pathlib import Path
import sys
import time

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from lock import GRID, FIRST, STOP, SITES, check, sha
from flowpack import pair


def load(folder):
    expected = json.loads((HERE/"lock-receipt.json").read_bytes())
    receipt = json.loads((folder/"lock-receipt.json").read_bytes())
    raw = (folder/"forecast.json").read_bytes()
    check(expected==receipt and receipt["locked"]<STOP and sha(raw)==receipt["payload"],"incorrect forecast")
    rows = json.loads(raw)
    check(len(rows)==len(SITES)*len(GRID)==receipt["forecasts"],"incorrect length")
    check({(s,t) for s in SITES for t in GRID}=={(r["site"],r["t"]) for r in rows},"clock gap")
    return rows,receipt


def sample(folder, site, meta, asof):
    bins = np.array(GRID)
    out = np.full((len(GRID),2),np.nan)
    present = set()
    for p in folder.glob(site+"_*.json.gz"):
        body = json.loads(gzip.decompress(p.read_bytes()))
        check(body["metadata"]["id"]==site,"observation station mismatch")
        present.add(sha(p.read_bytes()))
    # Reuse the original two-hour decoder on the two disjoint phases. It
    # requires the exact hour, or BOTH symmetric instrument readings at ±3 min.
    for parity in (0,1):
        values, report = pair(folder,site,bins[parity::2])
        check(report["deployment"]==meta["deployment"] and str(report["realtime"])==str(meta["realtime"]),
              "changed deployment")
        def by_number(items):
            return {str(b["num"]):b for b in items}
        check(by_number(report["bins"])==by_number(meta["bins"]), "changed bin positions")
        out[parity::2] = values[:,int(meta["realtime"])-1]
    out[bins+180>asof] = np.nan
    return out,sorted(present)


def metrics(rows, obs):
    valid = np.isfinite(obs).all(axis=1)
    stats = dict(n=int(valid.sum()),complete=bool(valid[-1] and valid.sum()>=24))
    if not valid.any():
        return stats
    results = {}
    for m in rows[0]["velocities"]:
        forecast = 100*np.array([r["velocities"][m] for r in rows])
        check(np.isfinite(forecast).all(),"nonfinite forecast")
        error = (forecast-obs)[valid]
        results[m] = dict(vectorRms=float(np.sqrt(np.mean(np.sum(error**2,axis=1)))),
                          eastNorthBias=error.mean(axis=0).tolist())
    return dict(**stats,cm_s=results)


def evaluate(folder, meters, asof):
    check(asof<=time.time(), "future measurements")
    rows, receipt = load(folder)
    meta = (HERE.parent/"bay_current_layers_20261231/flowpack.json").read_bytes()
    check(sha(meta)==receipt["sensors"],"changed sensor definition")
    sites = {}
    for site in SITES:
        subset = sorted((r for r in rows if r["site"]==site),key=lambda r:r["t"])
        definition = json.loads(meta)[site]
        check(all(r["bin"]==int(definition["realtime"]) for r in subset),"changed nominal bin")
        if asof<FIRST+180 or not (meters/(site+".json")).is_file():
            sites[site] = dict(n=0,complete=False,reason="Not yet measured")
            continue
        try:
            obs,checksums = sample(meters,site,definition,asof)
            sites[site] = dict(**metrics(subset,obs),files=checksums)
        except (KeyError,ValueError) as e:
            sites[site] = dict(n=0,complete=False,reason=str(e))
    return dict(asof=asof,sites=sites,pending=not all(s["complete"] for s in sites.values()))


if __name__=="__main__":
    predictions, observations, output = map(Path,sys.argv[1:4])
    result = evaluate(predictions,observations,int(time.time()))
    with output.open("x") as out:
        json.dump(result,out,indent=2,allow_nan=False)
        out.write("\n")
    print({k:v["n"] for k,v in result["sites"].items()})
