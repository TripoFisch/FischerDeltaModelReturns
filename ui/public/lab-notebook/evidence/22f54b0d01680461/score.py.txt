"""Verify only locked prospective predictions at a completed half-day cutoff."""
import argparse
from collections import defaultdict
from contextlib import closing
import json
from pathlib import Path
import time

import numpy as np

from lock import DAY, PARAMS, START, STOP, digest, require
from assess import save, tables
from fdmr_runner import ledger, contest


def validate(folder, expected, now):
    receipt=json.loads((folder/"receipt.json").read_bytes())
    require(receipt["type"]=="prospective","Rehearsals cannot be scored")
    require(receipt["sha256"]==expected==digest((folder/"predictions.json").read_bytes()),"Changed forecast")
    require(receipt["code"]["score.py"]==digest(Path(__file__).read_bytes()), "Scorer has changed")
    data=json.loads((folder/"predictions.json").read_bytes())
    require(START<=receipt["published"]==data["published"]<=receipt["locked"]<STOP,
            "Invalid lock window")
    require(receipt["issue"]==data["issue"]<=data["published"] and receipt["locked"]<now,
            "No elapsed time since lock")
    return data,receipt["locked"]


def verify(data, locked, db, end):
    observed=contest._Observations(db)
    summary={}
    stats={}
    for row in data["rows"]:
        key=(row["source"],row["site"],row["param"])
        require(observed.unit(*key)==PARAMS[key[-1]],"Verification units changed")
        pub=data["published"]
        stop=min(end,pub+14*DAY)
        _,t,y=ledger._readings(observed,*key,None,locked,stop)
        use=(t>locked)&(t<=stop)&np.isfinite(y)
        t,y=t[use],y[use]
        checks={}
        for i,target in enumerate(row["targets"]):
            if not locked<target<=stop:
                continue
            j=ledger._nearest(t,target)
            if j is None:
                continue
            sample=(abs(target-int(t[j])),target,i,float(y[j]))
            checks[int(t[j])]=min(checks.get(int(t[j]),sample),sample)
        days={(target-pub-1)//DAY+1 for _,target,_,_ in checks.values()}
        complete=end>=pub+14*DAY and len(days)==14
        group=row["cohort"]
        summary["/".join((group,*key))]=dict(days=sorted(days),pairs=len(checks),complete=complete)
        for measured,(distance,target,i,actual) in checks.items():
            require(distance<=1800 and measured>locked and target>locked,"Pair before lock")
            blocks=["elapsed","day"+str((target-pub-1)//DAY+1)]
            if complete:
                blocks.append("full")
                if target<=pub+3*DAY:
                    blocks.append("first3")
                if target>pub+7*DAY:
                    blocks.append("last7")
                if actual<=row["limits"][0]:
                    blocks.append("low")
                if actual>=row["limits"][1]:
                    blocks.append("high")
                if not distance:
                    blocks.append("exact")
            for block in blocks:
                loc=(group,row["param"],block,row["source"],row["site"])
                rec=stats.setdefault(loc,dict(times=set(),starts=set(),pairs=0,errors=defaultdict(list)))
                rec["times"].add(measured)
                rec["starts"].add(data["issue"])
                rec["pairs"]+=1
                for model,values in row["forecast"].items():
                    rec["errors"][model].append(values[i]-actual)
    return tables(stats),summary


def main():
    if not __debug__:
        raise RuntimeError("Enable validation checks")
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("lock",type=Path)
    p.add_argument("digest",help="SHA-256 recorded independently when the issue was locked")
    p.add_argument("observations",type=Path)
    p.add_argument("out",type=Path)
    p.add_argument("--cutoff",type=int,help="UTC half-day boundary, Unix seconds")
    args=p.parse_args()
    now=int(time.time())
    end=args.cutoff if args.cutoff is not None else now//43200*43200
    require(end<=now and end%43200==0,"Only completed UTC half days")
    data,locked=validate(args.lock,args.digest,end)
    with closing(contest._read_only(args.observations.resolve())) as db:
        (stations,summary),support=verify(data,locked,db,end)
    folder=args.out/str(end)
    folder.mkdir(parents=True,exist_ok=False)
    if stations:
        save(folder/"sites.csv",stations)
        save(folder/"summary.csv",summary)
    (folder/"support.json").write_text(json.dumps(dict(cutoff=end,lock=locked,stations=support,
         forecast_sha256=args.digest,observation_policy="current revisions"),indent=2,sort_keys=True)+"\n")
    print(folder,len(stations),"station rows",sum(x["complete"] for x in support.values()),"full station cohorts")


if __name__=="__main__":
    main()
