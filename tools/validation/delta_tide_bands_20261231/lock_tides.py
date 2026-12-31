"""Generate and lock all bands without evaluating later measurements."""
from __future__ import annotations

import argparse
from pathlib import Path
import time

import numpy as np

from tide_files import EARLIER, GAUGES, HERE, MONTHS, STEP, cutoff, save, series, sf
from tide_transfer import BUFFER, HORIZON, WEEK, compare
from hindcast_data import cases, hourly, panel, quarters


def calendar(blind):
    if blind:
        for key in MONTHS:
            yield key, cutoff(key), "independent", HORIZON
    else:
        for key, t, stop in cases():
            sf.require(0 < stop-t <= HORIZON*STEP and (stop-t)%3600==0,"horizon")
            yield key,t,"early" if key.startswith("early") else "challenge",(stop-t)//STEP


def inputs(base,site,blind,folder,store):
    if not blind:
        current, _ = panel(store,folder/"noaa",site)
    for key,t,group,horizon in calendar(blind):
        if blind:
            water,astro,proof = series(base,key,site)
        else:
            water, _, astro = current
            proof = {"control":sf.digest(EARLIER/"predictions.json")}
        y = quarters(water,t-WEEK*STEP,t,STEP if site=="MRZ" else 360)
        a = np.array([astro.get(t+j*STEP,np.nan) for j in range(-WEEK-BUFFER,horizon+BUFFER+1)])
        yield key,t,group,y,a,proof


def seal(base,blind=False,folder=None,store=None):
    sf.environment()
    if blind:
        sf.require(not (base/"later").exists(),"no refit after verification")
    region = "blind" if blind else "development"
    dest = base/region
    dest.mkdir(parents=True,exist_ok=True)
    sf.require(not (dest/(region+"-lock.json")).exists(),"already sealed")
    evidence = {}
    for site,station in GAUGES.items():
        for key,t,group,y,a,proof in inputs(base,site,blind,folder,store):
            token = key+"-"+station
            row = evidence[token] = dict(site=site,key=key,t=t,group=group,sources=proof,
                                         steps=len(a)-2*BUFFER-WEEK-1,coverage=hourly(y),cutoff=bool(np.isfinite(y[-1])),
                                         astronomical=bool(np.isfinite(a).all()))
            if not (row["coverage"]>=.8 and row["cutoff"] and row["astronomical"]):
                row["reason"]="cutoff, history or astronomical support"
                continue
            values,fits = compare(y,a,site=="MRZ")
            if not blind:
                prior = sf.read(EARLIER/"predictions.json")["cases"][token]
                if "sha256" in prior:
                    source = folder/"sealed"/(token+".npz")
                    sf.require(sf.digest(source)==prior["sha256"],"control source")
                    with np.load(source,allow_pickle=False) as old:
                        np.testing.assert_allclose(old["control"],values["tide"],rtol=0,atol=1.e-12)
                    row["reproduced"]=True
            path = dest/(token+".npz")
            if path.exists():
                with np.load(path,allow_pickle=False) as partial:
                    sf.require(set(partial.files)==set(values) and all(np.array_equal(partial[k],v)
                               for k,v in values.items()),"unsealed partial changed")
            else:
                with path.open("xb") as f:
                    np.savez_compressed(f,**values)
            row.update(sha256=sf.digest(path),fit=fits)
    save(dest/(region+"-lock.json"),dict(sealed=int(time.time()),records=evidence,
         code={f:sf.digest(HERE/f) for f in ("tide_files.py","tide_transfer.py","lock_tides.py")}))
    print(region,"forecasts",sum("sha256" in r for r in evidence.values()),"of",len(evidence),
          "reproduced",sum(bool(r.get("reproduced")) for r in evidence.values()))


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("base",type=Path)
    p.add_argument("--blind",action="store_true")
    p.add_argument("--folder",type=Path)
    p.add_argument("--store",type=Path)
    seal(**vars(p.parse_args()))
