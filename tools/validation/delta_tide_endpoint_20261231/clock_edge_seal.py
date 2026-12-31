"""Freeze geographically matched predictions and controls before seeing outcomes."""
from __future__ import annotations

import argparse
from pathlib import Path
import time

import numpy as np

from clock_edge_files import HERE, MONTHS, SITES, STEP, issue, save, series, sf
from clock_edge_math import BUFFER, HORIZON, WEEK, calculate, check
from hindcast_data import hourly, quarters


def seal(base):
    sf.environment()
    synthetic=check()
    store=base/"coastal"
    dest=store/"sealed"
    dest.mkdir(exist_ok=True)
    lock=dest/"edge-lock.json"
    sf.require(not lock.exists() and not (store/"later").exists(),"already locked")
    evidence={}
    for key in MONTHS:
        t=issue(key)
        for site,(measured,predicted) in SITES.items():
            raw,source=series(base,key,site)
            y=quarters(raw["target"],t-WEEK*STEP,t,STEP if site=="MRZ" else 360)
            for mode in (["reference","local"] if "local" in raw else ["reference"]):
                tide_id=predicted if mode=="reference" else measured
                series_map=raw[mode]
                a=np.array([series_map.get(t+j*STEP,np.nan)
                           for j in range(-WEEK-BUFFER,HORIZON+BUFFER+1)])
                token=key+"-"+measured+"-"+tide_id
                row=evidence[token]=dict(site=site,key=key,measured=measured,tide=tide_id,
                     mode=mode,sources=source,hours=hourly(y),cutoff=bool(np.isfinite(y[-1])),
                     astronomy=bool(np.isfinite(a).all()))
                if row["hours"]<.8 or not row["cutoff"] or not row["astronomy"]:
                    continue
                data,spec=calculate(y,a,measured,tide_id,site=="MRZ")
                if mode=="local" or spec["tide"]["lag_min"]!=0.:
                    sf.require(all(x is data["tide"] for x in data.values()),"guard failed")
                f=dest/(token+".npz")
                if not f.exists():
                    with f.open("xb") as stream:
                        np.savez_compressed(stream,**data)
                else:
                    with np.load(f,allow_pickle=False) as partial:
                        sf.require(all(np.array_equal(partial[k],v) for k,v in data.items()),"partial changed")
                row.update(parameters=spec,sha256=sf.digest(f))
    sources={k:sf.read(store/"catalogue"/(k+".source")) for k in ("waterlevels","tidepredictions")}
    scripts={n:sf.digest(HERE/n) for n in ("clock_pairs.py","clock_edge_files.py",
                                          "clock_edge_math.py","clock_edge_seal.py")}
    save(lock,dict(records=evidence,synthetic=synthetic,sealed=int(time.time()),sources=sources,code=scripts))
    with (dest/"lock.sha256").open("x") as fp:
        fp.write(sf.digest(lock)+"\n")
    print(sf.digest(lock),sum("sha256" in r for r in evidence.values()),"of",len(evidence))


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("base",type=Path)
    p.add_argument("--check",action="store_true")
    args=p.parse_args()
    if args.check:
        print(check())
    else:
        seal(args.base)
