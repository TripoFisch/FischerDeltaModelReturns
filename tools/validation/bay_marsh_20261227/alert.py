"""A causal screening test. Never alter or discard an observation."""
import csv
import hashlib
import json
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
BASE = HERE.parent / "bay_clock_20261227/history.csv"
H = 3600


def flags(q, upstream, lag):
    active = False
    alerts, missing, starts = set(), set(), []
    for t in range(min(upstream)+lag, max(q)+1, H):
        if t not in q or t-lag not in upstream or upstream[t-lag] <= 0:
            active = False
            missing.add(t)
            continue
        if q[t] >= 0.5*upstream[t-lag]:
            active = False
            continue
        if not active:
            times = range(t-5*H,t+1,H)
            if not all(k in q and k-lag in upstream and upstream[k-lag]>0
                       and q[k] < 0.5*upstream[k-lag] for k in times):
                continue
            u = [upstream[k-lag] for k in times]
            if max(u)-min(u) >= 0.1*np.median(u):
                continue
            active = any(
                k-H in q and k in q and k-H-lag in upstream and k-lag in upstream
                and min(upstream[k-H-lag],upstream[k-lag])>0
                and q[k-H]>=0.8*upstream[k-H-lag] and q[k]<0.5*upstream[k-lag]
                for k in range(t-23*H,t+1,H))
            if active:
                starts.append(t)
        if active:
            alerts.add(t)
    return alerts, missing, starts


def compare(q,up):
    alerts,missing,starts = flags(q,up,3*H)
    result = {"alerts":len(alerts),"first_hours":starts,"unsupported":len(missing)}
    for lead in (1,3,6,12,24):
        scores = []
        for t in sorted(q):
            if t-3*H not in up or t+lead*H not in q:
                continue
            candidate = up[t-3*H] if t in alerts else q[t]
            future = q[t+lead*H]
            scores.append((q[t]-future,candidate-future,t in alerts))
        z = np.array(scores)
        result[str(lead)] = {}
        for name,data in [("all",z),("flagged",z[z[:,2]==1])]:
            result[str(lead)][name] = {
                "n":len(data),
                "rms_hold_release": (np.mean(data[:,:2]**2,axis=0)**0.5).tolist() if len(data) else None}
    return result


def evaluate():
    out = {"sha256": {p.name:hashlib.sha256(p.read_bytes()).hexdigest()
                      for p in (Path(__file__),BASE)}}
    with BASE.open() as f:
        raw = list(csv.DictReader(f))
    for month in ("april","november"):
        q,u = ({int(r["time"]):float(r["value"]) for r in raw
                if r["period"]==month and r["site"]==site} for site in ("GRL","THA"))
        out[month] = compare(q,u)
        alerts = flags(q,u,3*H)[0]
        for t in sorted(u)[::19]:
            observed = [{k:v for k,v in z.items() if k<=t} for z in (q,u)]
            if all(observed):
                assert flags(*observed,3*H)[0] == {k for k in alerts if k<=t}
    return out


if __name__=="__main__":
    print(json.dumps(evaluate(),indent=2,allow_nan=False))
