"""Seal the 2023 forecasts before collecting the measured outcomes."""
from __future__ import annotations

import argparse
from pathlib import Path
import time

import numpy as np

from clock_files import (GAUGES,HERE,MONTHS,OBSERVATION,PREDICTION,STEP,
                         cutoff,save,series,sf)
from clock_math import levels,synthetic
from hindcast_data import hourly, quarters
from tide_transfer import BUFFER,HORIZON,WEEK


def seal(base):
    sf.environment()
    sf.require(not (base/"later").exists(),"cannot reissue after observation requests")
    dest = base/"sealed"
    dest.mkdir(exist_ok=True)
    sealed = dest/"clock-lock.json"
    sf.require(not sealed.exists(),"locked")
    trial = synthetic()
    sf.require(max(trial["maximum_min"][k] for k in ("signed","differences"))<.15,
               "short phase recovery")
    rows = {}
    for key in MONTHS:
        for site,station in GAUGES.items():
            t = cutoff(key)
            field,prediction,proof = series(base,key,site)
            sf.require(all(j<=t for j in field),"future source")
            y = quarters(field,t-WEEK*STEP,t,STEP if site=="MRZ" else 360)
            a = np.array([prediction.get(t+j*STEP,np.nan) for j in range(-WEEK-BUFFER,HORIZON+BUFFER+1)])
            token = key+"-"+station
            row = rows[token] = dict(site=site,issue=t,month=key,observed=OBSERVATION[site],
                                     prediction=PREDICTION[site],inputs=proof,coverage=hourly(y),
                                     cutoff=bool(np.isfinite(y[-1])),astronomy=bool(np.isfinite(a).all()))
            if row["coverage"]<.8 or not row["cutoff"] or not row["astronomy"]:
                continue
            values,fit = levels(y,a,site)
            path = dest/(token+".npz")
            if path.exists():
                with np.load(path,allow_pickle=False) as old:
                    sf.require(set(values)==set(old.files) and all(np.array_equal(old[k],v) for k,v in values.items()),
                               "partial file changed")
            else:
                with path.open("xb") as f:
                    np.savez_compressed(f,**values)
            row.update(sha256=sf.digest(path),fit=fit)
    evidence = {name:sf.digest(HERE/name) for name in ("clock_files.py","clock_math.py","clock_seal.py")}
    save(sealed,dict(records=rows,code=evidence,sealed=int(time.time()),synthetic=trial))
    with (dest/"lock.sha256").open("x") as f:
        f.write(sf.digest(sealed)+"\n")
    print(sf.digest(sealed),sum("sha256" in r for r in rows.values()),"of",len(rows),trial["maximum_min"])


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("base",type=Path)
    parser.add_argument("--check",action="store_true")
    args=parser.parse_args()
    if args.check:
        print(synthetic()["maximum_min"])
    else:
        seal(args.base)
