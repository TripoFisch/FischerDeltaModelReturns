"""Lock one prospective Delta salt study from a read-only forecast ledger.

Only the original paired issue and pre-publication station snapshots may be
used. The numerical file is private. Preserve the small receipt independently.
"""
import argparse
from collections import Counter
from contextlib import closing
from datetime import datetime, timezone
import hashlib
import json
import math
import os
from pathlib import Path
import sqlite3
import sys
import time
import zlib

import numpy as np

HERE = Path(__file__).resolve().parent
PARENT = HERE.parent
for module in ("salt_vintage", "salt_provenance", "river_memory"):
    sys.path.insert(0, str(PARENT/(module+"_20261231")))

from fdmr_runner import baselines, ledger
import memory
import predict
import vintage

DAY = 86400
START = int(datetime(2026,12,31,6,20,tzinfo=timezone.utc).timestamp())
STOP = int(datetime(2026,12,31,12,tzinfo=timezone.utc).timestamp())
REHEARSAL = 1798683881
PARAMS = {"salinity": "psu", "specific_conductance":"uS/cm"}


def require(condition, text):
    if not condition:
        raise ValueError(text)


def encode(obj):
    return (json.dumps(obj, separators=(",",":"), sort_keys=True, allow_nan=False)+"\n").encode()


def digest(b):
    return hashlib.sha256(b).hexdigest()


def identify(db, start, stop):
    rows = db.execute("""
        SELECT cycle, published, count(DISTINCT kind) AS n
        FROM publication_receipts WHERE kind IN ('live','live:ours')
        AND published>=? AND published<? GROUP BY cycle,published
        HAVING n=2 ORDER BY published,cycle LIMIT 1
    """,(start,stop)).fetchone()
    require(rows, "No qualifying paired issue")
    issue, pub, _ = rows
    versions = {}
    for kind, recorded, made in db.execute(
            "SELECT kind,recorded,made FROM cycles WHERE cycle=? AND kind IN ('live','live:ours')", (issue,)):
        info = ledger._made(made)
        require(info and ledger.stamp(info["now"]) == issue and issue <= recorded <= pub,
                "Invalid issue or capture clock")
        versions[kind] = dict(version=info.get("version"), recorded=recorded,
                              forcing=predict.reference(info), model=info["model_version"],
                              release=info["release"], token=info.get("publication_token"))
    a, b = versions["live"], versions["live:ours"]
    require(a["version"]=="dsm2" and b["version"]=="ours", "Expected reference and native Delta")
    require(a["forcing"] and a["forcing"]==b["forcing"] and a["token"] and a["token"]==b["token"],
            "Reference issue or publication token mismatch")
    return issue, pub, versions


def station(ts, y, issue, axis, raw):
    """Independent local tide plus a bounded change from the entire issued trajectory."""
    if len(ts)<100 or ts[-1]-ts[0]<7*DAY or issue-ts[-1]>21600:
        return None
    require(ts[-1]<=issue and np.all(np.diff(ts)>0) and np.all(np.isfinite(y)), "Invalid history")
    fit = baselines.fit_tide(ts,y,issue)
    recent = ts >= issue-25*3600
    if fit is None or recent.sum()<3:
        return None
    coeff = fit[0]
    h = (axis-issue)/3600.
    require(axis[0]==issue and np.all(np.diff(axis)>0), "Missing or repeated forecast time")
    def tide(at):
        return baselines.harmonics(at-issue) @ coeff - coeff[0]
    residual = y[recent]-tide(ts[recent])
    level = np.median(residual)
    local = level + tide(axis)
    lo, hi = np.quantile(y,[.10,.90])
    slow = memory.smooth(h,raw)
    change = min(1., (hi-lo)/max(1e-8,np.ptp(raw))) * (slow - slow[0])
    candidates = dict(hold=np.full_like(h,y[-1]), tide=local, trend=local+change,
                      gradual=local-np.expm1(-h/25.)*change,
                      delayed=local+np.clip((h-25)/50.,0,1)*change,
                      residual=local+(residual[-1]-level)*np.exp(-h/25.))
    return dict(limits=[lo,hi], history_count=len(ts), last=int(ts[-1]),
                history_digest=digest(encode([ts.tolist(),y.tolist()])),
                forecasts={k:np.maximum(0,v) for k,v in candidates.items()})


def make(db,start,stop):
    issue,pub,versions=identify(db,start,stop)
    support=Counter()
    points = {pid: (reach,source,site,param,field)
              for pid,reach,source,site,param,field in db.execute(
                  "SELECT id,reach,source,site,parameter,field FROM points WHERE reach='delta'")
              if param in PARAMS}
    models = [predict.read_cycle(db,issue,kind,points) for kind in ("live:ours","live")]
    rows=[]
    for key,values in sorted(models[0].items()):
        _,source,site,param,field=key
        support[param+"_starts"]+=1
        ref=models[1].get(key,{})
        if not values.get(issue) or not ref.get(issue):
            support["missing_anchor"]+=1
            continue
        pid=values[issue][0]
        axis=np.array(sorted(t for t,v in values.items() if v and v[0]==pid and ref.get(t)
                             and issue<=t<=pub+14*DAY))
        if axis[-1]<=pub:
            support["no_future"]+=1
            continue
        anchors=db.execute("SELECT state FROM baseline_snapshots WHERE cycle=? AND kind='live:ours' "
                           "AND point=?",(issue,pid)).fetchone()
        if not anchors:
            support["no_history"]+=1
            continue
        state=json.loads(anchors[0])
        require(state["unit"]==PARAMS[param],"Incompatible units")
        if predict.archive(state,issue,versions["live:ours"]["recorded"],pub) is None:
            support["insufficient_at_publication"]+=1
            continue
        history=json.loads(zlib.decompress(bytes.fromhex(state['history_zlib_hex'])))["rows"]
        label=dict(issue=issue,kind="live:ours",source=source,site=site,param=param)
        original=np.array([values[t][1] for t in axis])
        paired=np.array([ref[t][1] for t in axis])
        for name,history_fn in (("strict",vintage.vintage),("captured",vintage.capture)):
            t,y=history_fn(db,label,history,support)
            candidate=station(t,y,issue,axis,original)
            if not candidate:
                support[name+"_unsupported"]+=1
                continue
            support[name+"_"+param]+=1
            future=axis>pub
            estimates=candidate.pop("forecasts")
            estimates.update(issued=original, DSM2=paired)
            rows.append(dict(cohort=name,source=source,site=site,param=param,field=field,
                             snapshot=state["history_sha256"],targets=axis[future].tolist(),
                             forecast={k:v[future].tolist() for k,v in estimates.items()},**candidate))
    labels=[(r["source"],r["site"],r["param"],r["cohort"]) for r in rows]
    require(len(set(labels))==len(labels),"Repeated gauge")
    return dict(issue=issue,published=pub,versions=versions,support=dict(support),rows=rows)


def main():
    if not __debug__:
        raise RuntimeError("Run with assertions enabled")
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("ledger", type=Path)
    p.add_argument("output_parent",type=Path)
    p.add_argument("--rehearse", action="store_true")
    args=p.parse_args()
    os.umask(0o077)
    stage=args.output_parent/("rehearsal-0115" if args.rehearse else "locked-0620")
    require(not stage.exists(),"Already locked. Do not replace.")
    start,stop=(REHEARSAL,REHEARSAL+1) if args.rehearse else (START,STOP)
    if not args.rehearse:
        require(START<=time.time()<STOP,"Outside the registration window")
    source=args.ledger.resolve(strict=True)
    require(source.name=="sf-bay-delta.sqlite" and source.parent.name=="ledger","Expected Delta ledger")
    with closing(sqlite3.connect(source.as_uri()+"?mode=ro",uri=True)) as db:
        db.execute("PRAGMA query_only=ON")
        db.execute("BEGIN")
        result=make(db,start,stop)
    if not args.rehearse:
        require(result["published"]<=time.time()<STOP, "No contemporaneous issue")
    blob=encode(result)
    signatures={Path(p).name:digest(Path(p).read_bytes()) for p in (
        HERE/"plan.md",HERE/"score.py",__file__,predict.__file__,memory.__file__,vintage.__file__,
        baselines.__file__,ledger.__file__)}
    stage.mkdir(mode=0o700)
    with (stage/"predictions.json").open("xb") as f:
        f.write(blob)
        f.flush()
        os.fsync(f.fileno())
    locked=math.ceil(time.time())
    receipt=dict(type="rehearsal" if args.rehearse else "prospective",
                 sha256=digest(blob), issue=result["issue"], published=result["published"],
                 locked=locked, support=result["support"], code=signatures,
                 release=result["versions"]["live:ours"]["release"],
                 eligible_targets=sum(t>locked for r in result["rows"] for t in r["targets"]))
    with (stage/"receipt.json").open("xb") as f:
        f.write(encode(receipt))
        f.flush()
        os.fsync(f.fileno())
    for file in stage.iterdir():
        file.chmod(0o400)
    stage.chmod(0o500)
    print(json.dumps(receipt,indent=2))


if __name__=="__main__":
    main()
