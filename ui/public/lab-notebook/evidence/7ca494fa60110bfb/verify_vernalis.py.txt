"""Verify matured segments only. Keep actual private-lock and measurement support."""
import argparse
import csv
from contextlib import closing
from pathlib import Path
import sqlite3
import sys
import time

import numpy as np

sys.path.insert(0,str(Path(__file__).resolve().parent))
from lock_vernalis import gate,registered,require,DAY,H,OUT
from generate import site_id
from verify_forward import bands

STEP=900
HALF=DAY//2


def validate(folder,digest,through):
    proof=gate.read(folder/"receipt.json")
    path=folder/"predictions.json"
    require(proof["type"]=="prospective-vernalis","Wrong forecast type")
    require(proof["sha256"]==digest==gate.sha(path.read_bytes()),"Forecast digest changed")
    data=gate.read(path)
    registered_code=registered()
    require(proof["source"]==registered_code and data["source_registration"]==gate.sha(gate.encode(registered_code)),
            "Registered files changed")
    issue,pub,stamp=proof["issue"],proof["published"],proof["locked"]
    require(data["station"]==OUT and data["issue"]==issue and data["published"]==pub,"Clock or station changed")
    require(gate.CAPTURE<=proof["preissue"]["sealed"]<gate.CUT<=issue<=pub and gate.FIRST<=pub<gate.LAST
            and pub<=stamp<gate.STOP,"Invalid private window")
    require(max(pub+HALF,stamp+1)<=through<=time.time(),"Unelapsed or future verification")
    return data,stamp


def scores(data,stamp,through,observations):
    pub=data["published"]
    axis=data["times"]
    require(axis==list(range(data["issue"]+STEP,data["issue"]+14*DAY+1,STEP)),"Missing quarter hour")
    own={k:dict(zip(axis,q,strict=True)) for k,q in data["forecast"].items()}
    agency=dict(data["provider"])
    for panel in ("research","provider"):
        models=own.copy()
        plans=list(bands(pub,through))
        if panel=="provider":
            if not agency:
                continue
            require(all(t%H==0 and pub<t<=axis[-1] for t in agency),"Invalid source time")
            models["cnrfc"]=agency
            plans=[]
            if through>=pub+DAY and max(agency)>=pub+DAY-H:
                plans.append(("day1",pub,pub+DAY))
            if through>=max(agency):
                plans.append(("issued_span",pub,max(agency)))
        for label,lo,hi in plans:
            planned=[s for s in axis if lo<s<=hi and (panel!="provider" or s%H==0)]
            actual=[s for s in planned if s>stamp and (panel!="provider" or s in agency)]
            paired=[t for t in actual if t in observations and np.isfinite(observations[t])]
            adequate=True
            for day in range(lo,hi,DAY):
                targets=[t for t in planned if max(day,stamp)<t<=day+DAY]
                if not targets or sum(t in paired for t in targets)<.75*len(targets):
                    adequate=False
            for k,path in models.items():
                x=np.asarray([path[s]-observations[s] for s in paired])
                yield dict(panel=panel,period=label,method=k,issue=data["issue"],published=pub,private_lock=stamp,
                           planned=len(planned),after_lock=len(actual),n=len(paired),usable=adequate,
                           first_epoch=paired[0] if paired else None,last_epoch=paired[-1] if paired else None,
                           rmse=float(np.sqrt(np.mean(x*x))) if adequate else None,
                           mae=float(np.mean(abs(x))) if adequate else None,
                           bias=float(np.mean(x)) if adequate else None)


def verdict(rows):
    eligible={(r["panel"],r["period"],r["method"]):r for r in rows if r["usable"]}
    for panel,band,methods in (("research","day1",("hold","branch")),("research","all14",("hold","branch")),
                               ("research","days2_7",("branch",)),("research","days8_14",("branch",)),
                               ("provider","day1",("cnrfc",)),("provider","issued_span",("cnrfc",))):
        for k in methods:
            v=eligible.get((panel,band,"agreement"))
            base=eligible.get((panel,band,k))
            if not v or not base:
                result="pending, blocked or unsupported"
            elif band in ("days2_7","days8_14"):
                result="pass" if v["rmse"]<=1.05*base["rmse"] else "fail"
            else:
                result="pass" if all(v[m]<base[m] for m in ("rmse","mae")) else "fail"
            yield panel,band,k,result


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("folder",type=Path)
    p.add_argument("digest")
    p.add_argument("observations",type=Path)
    p.add_argument("through",type=int)
    p.add_argument("output",type=Path)
    args=p.parse_args()
    data,stamp=validate(args.folder,args.digest,args.through)
    with closing(sqlite3.connect(args.observations.resolve().as_uri()+"?mode=ro",uri=True,timeout=.5)) as db:
        obs=dict(db.execute("SELECT t,value FROM obs WHERE series_id=? AND t>? AND t<=? AND fetched_at>0 "
                            "AND fetched_at<=? AND value IS NOT NULL",(site_id(db),stamp,args.through,args.through)))
    table=list(scores(data,stamp,args.through,obs))
    require(table,"No mature bands")
    with args.output.open("x",newline="") as f:
        output=csv.DictWriter(f,fieldnames=table[0],lineterminator="\n")
        output.writeheader()
        output.writerows(table)
    for status in verdict(table):
        print(*status)


if __name__=="__main__":
    main()
