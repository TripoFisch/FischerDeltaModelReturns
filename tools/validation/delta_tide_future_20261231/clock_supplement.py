"""Reuse a single, independently receipted primary issue. No network calls."""
from __future__ import annotations

import argparse
from pathlib import Path
import sys
import time

import numpy as np

HERE=Path(__file__).resolve().parent
LIB=HERE.parent if (HERE.parent/"delta_tide_network_20261231").is_dir() else Path.cwd()/"tools/validation"
sys.path[:0]=[str(LIB/"delta_native_pressure_issue_20261231"),str(LIB/"delta_tide_network_20261231")]
from seal_issue import CLOSE, CUTOFF, DAY, SITE, package
from pressure_messages import digest, read, require, write
from records import extract, series
from clock_boundary import make, sf
from tide_transfer import HORIZON
from tidefit import fit

FIRST=CUTOFF+3*3600
END=CUTOFF+14*86400
LOCK_DEADLINE=CUTOFF+3600


def original(base,expected):
    receipt=base/"sealed/issued.json"
    require(digest(receipt.read_bytes())==expected,"different pressure lock")
    lock=read(receipt)
    require(lock["record"]["status"]=="ready" and lock["site"]==SITE and lock["cutoff"]==CUTOFF
            and lock["first"]==FIRST and lock["end"]==END,"different issue")
    require(CUTOFF<=lock["history_locked"]<=lock["sealed"]<CLOSE,"primary clocks")
    attempt=base/f"slot-{lock['slot']}"
    arrays,details=package(base,attempt,lock["history_locked"])
    row=lock["record"]
    require(all(v==row[k] for k,v in details.items()),"primary metadata")
    file=base/"sealed"/row["file"]
    require(digest(file.read_bytes())==row["sha256"],"primary forecast")
    with np.load(file,allow_pickle=False) as src:
        for k,v in arrays.items():
            np.testing.assert_array_equal(src[k],v)
    return lock,attempt


def issue(out,base,expected):
    sf.environment()
    require(CUTOFF<=time.time()<LOCK_DEADLINE and not (base/"targets").exists(),"issue window closed")
    lock,attempt=original(base,expected)
    field,_,tide,details=series(attempt,DAY,SITE,False)
    require(all(t<=CUTOFF for t in field) and details["last"]<=lock["history_locked"],
            "later readings")
    ticks,values=extract(field,CUTOFF-7*86400,CUTOFF,900)
    earlier={int(t):float(v) for t,v in zip(ticks,values) if np.isfinite(v)}
    require(CUTOFF in earlier and np.isfinite(values[1:]).reshape(-1,4).any(axis=1).mean()>=.8,
            "exact observed history")
    forecasts,parameters,supported=make(earlier,tide,CUTOFF,END,tide)
    dest=out/"future-clock"
    dest.mkdir()
    file=dest/"predictions.npz"
    with file.open("xb") as f:
        np.savez_compressed(f,**forecasts)
    sealed=int(time.time())
    require(lock["sealed"]<=sealed<LOCK_DEADLINE,"late issue")
    write(dest/"timing-lock.json",dict(pressure_receipt=expected,requested=lock["requested"],
          source_received=details["last"],cutoff=CUTOFF,sealed=sealed,first=FIRST,first_lead=FIRST-sealed,
          end=END,neighbor=supported,parameters=parameters,sha256=digest(file.read_bytes()),
          source=details["digest"],code=digest(Path(__file__).read_bytes())))
    print("sealed",digest((dest/"timing-lock.json").read_bytes()),parameters)


def verify(out,base,expected):
    require(time.time()>=END,"wait for complete horizon")
    root=out/"future-clock"
    file=root/"timing-lock.json"
    require(digest(file.read_bytes())==expected,"timing receipt")
    lock=read(file)
    require(lock["sealed"]<FIRST and lock["code"]==digest(Path(__file__).read_bytes()),"lock")
    primary=base/"sealed/issued.json"
    require(digest(primary.read_bytes())==lock["pressure_receipt"],"primary pressure lock")
    obs,_,_,target=series(base,DAY,SITE,True,END)
    path=root/"predictions.npz"
    require(digest(path.read_bytes())==lock["sha256"],"forecast hash")
    with np.load(path,allow_pickle=False) as src:
        fields=dict(src)
    stamps,y=extract(obs,FIRST,END,900)
    grid=np.arange(1,HORIZON+1)*900+CUTOFF
    ids=(stamps-CUTOFF)//900-1
    np.testing.assert_array_equal(grid[ids],stamps)
    actual=np.full(HORIZON,np.nan)
    actual[ids]=y
    results={}
    for name,slice_ in dict(full=slice(None),first=slice(96),week1=slice(672),week2=slice(672,None)).items():
        valid=np.isfinite(actual[slice_])
        n=valid.reshape(-1,4).any(axis=1).sum()
        row=results[name]=dict(observations=int(valid.sum()),hours=int(n),expected=len(valid)//4)
        if n>=.8*row["expected"]:
            row["rms_cm"]={k:float(100*np.sqrt(np.mean((v[slice_][valid]-actual[slice_][valid])**2)))
                           for k,v in fields.items()}
    if "rms_cm" in results["full"]:
        results["shape"]=fit(np.flatnonzero(np.isfinite(actual)),dict(observed=actual,**fields),.03048)
    write(root/"timing-score.json",dict(scores=results,observations=target["digest"],forecast=expected))
    print(results["full"])


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("out",type=Path)
    p.add_argument("base",type=Path)
    p.add_argument("expected")
    p.add_argument("--verify",action="store_true")
    args=p.parse_args()
    (verify if args.verify else issue)(args.out,args.base,args.expected)
