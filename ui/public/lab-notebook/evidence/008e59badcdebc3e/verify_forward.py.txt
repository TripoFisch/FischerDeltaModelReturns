"""Check the actual locked North Bay issue without scoring pre-delivery time."""
from contextlib import closing
from pathlib import Path
import argparse
import hashlib
import json
import math
import sqlite3
import time

import numpy as np


def checked(packet, receipt):
    body = packet.read_bytes()
    stamp = json.loads(receipt.read_bytes())
    if hashlib.sha256(body).hexdigest() != stamp["sha256"]:
        raise ValueError("forecast receipt mismatch")
    d = json.loads(body)
    if not (stamp["issued"] == d["issue"] < d["calculated_at"] <= stamp["saved_at"]):
        raise ValueError("issue timing")
    if not all(v["latest"] <= d["cutoff"] and v["receipt"] <= d["issue"]
               for v in d["inputs"].values()):
        raise ValueError("post-cutoff forcing")
    if d["first"] != d["issue"]+3600 or d["step"] != 3600 or d["hours"] != 336:
        raise ValueError("target support")
    return d, stamp


def observed(db, site, targets, cutoff):
    rows = db.execute("""SELECT t,value,fetched_at FROM obs JOIN series ON obs.series_id=series.id
        WHERE source='noaa-tides' AND site=? AND parameter='water_level' AND unit='m'
        AND t BETWEEN ? AND ? AND fetched_at<=? AND value IS NOT NULL""",
        (site,int(targets[0]),int(targets[-1]),cutoff)).fetchall()
    values = {t:v for t,v,f in rows if t<=cutoff}
    return np.array([values.get(int(t),np.nan) for t in targets])


def metrics(measured, predictions, valid, threshold):
    mask=valid & np.isfinite(measured)
    for v in predictions.values():
        mask &= np.isfinite(v)
    n=int(mask.sum())
    out={"matched_hours":n,"required_hours":threshold,"ready":n>=threshold}
    if n>=threshold:
        scores={}
        for arm,pred in predictions.items():
            error=(pred-measured)[mask]
            scores[arm]=float(100*np.sqrt(np.mean((error-error.mean())**2)))
        out["centered_cm"]=scores
    return out


def check(d, stamp, db, cutoff):
    target=d["first"]+np.arange(d["hours"])*d["step"]
    valid=(target>stamp["saved_at"])&(target<=cutoff)
    results={}
    for site,control in d["local_mllw"].items():
        measured=observed(db,site,target,cutoff)
        models={arm:np.array(y["stage_mllw"][site]["values_m"]) for arm,y in d["native"].items()}
        models["local"]=np.asarray(control)
        if not all(v.shape==target.shape for v in models.values()):
            raise ValueError("forecast length")
        site_result={"full":metrics(measured,models,valid,269),
                     "days":[metrics(measured,models,valid&(np.arange(336)//24==j),20)
                             for j in range(14)]}
        if "production" in d:
            native=d["production"]
            q=native["sites"][site]
            y=np.full(len(target),np.nan)
            v=q["values_m"]
            if q["within_1km"] and q["separation_m"]<=1000:
                y[:len(v)]=np.asarray(v,dtype=float)
            support=valid&(target<=native["native_through"])
            site_result["shared"]=metrics(measured,dict(models,production_mesh=y),support,24)
        results[site]=site_result
    return dict(receipt=stamp,checked_at=cutoff,private=True,sites=results)


if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("packet",type=Path)
    p.add_argument("receipt",type=Path)
    p.add_argument("store",type=Path)
    p.add_argument("out",type=Path)
    args=p.parse_args()
    packet,receipt=checked(args.packet,args.receipt)
    cutoff=math.floor(time.time())
    with closing(sqlite3.connect(args.store.resolve().as_uri()+"?mode=ro",uri=True)) as con:
        con.execute("PRAGMA query_only=ON")
        con.execute("BEGIN")
        out=check(packet,receipt,con,cutoff)
    with args.out.open("x") as f:
        json.dump(out,f,indent=2,allow_nan=False)
        f.write("\n")
