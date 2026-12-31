"""An unchanged forecast comparison with retrospective observation stress checks."""
from collections import defaultdict, Counter
from contextlib import closing
from datetime import datetime,timezone
from pathlib import Path
import argparse
import csv
import json

import numpy as np
from assess import windows
from fdmr_runner import contest
from predict import START,END,DAY
from pairs import digest
from replay import STEP
from two_arms import OUT,DONORS


def changes(values,t,floor):
    """Expose every screening term. The current and next readings are not in the scale."""
    if any(k not in values for k in (t-STEP,t,t+STEP)):
        return dict(status="missing_neighbor")
    previous = [abs(values[s]-values[s-STEP]) for s in range(t-DAY,t,STEP)
                if s in values and s-STEP in values]
    if len(previous)<48:
        return dict(status="short_history")
    a,b=values[t]-values[t-STEP],values[t+STEP]-values[t]
    typical=float(np.median(previous))
    tested= a*b<0 and min(abs(a),abs(b))>12*max(typical,floor) and abs(a+b)<=.1*min(abs(a),abs(b))
    return dict(status="review" if tested else "ordinary",prior_pairs=len(previous),
                median_step=typical,rise=a,following=b,neighbor_difference=abs(a+b))


def loaded(db,source,site,parameter):
    found=db.execute("SELECT id,unit FROM series WHERE source=? AND site=? AND parameter=?",
                     (source,site,parameter)).fetchall()
    if not found:
        return {}
    assert len(found)==1 and found[0][1]==("m3/s" if parameter=="discharge" else "m")
    raw=db.execute("SELECT t,value FROM obs WHERE series_id=? AND t BETWEEN ? AND ? AND value IS NOT NULL",
                   (found[0][0],START-DAY-STEP,END)).fetchall()
    return {t:q for t,q in raw if np.isfinite(q)}


def context(db):
    discharge=loaded(db,"usgs",OUT,"discharge")
    others={"Vernalis_stage_m":loaded(db,"usgs",OUT,"gage_height"),
            "Mossdale_stage_m":loaded(db,"cdec","MSD","gage_height")}
    others.update({s+"_flow_m3s":loaded(db,"usgs",s,"discharge") for s in DONORS})
    tested={t:changes(discharge,t,.1) for t in sorted(discharge) if START<=t<=END}
    counts=dict(Counter(row["status"] for row in tested.values()))
    flags={t for t,row in tested.items() if row["status"]=="review"}
    report=[]
    for t in sorted(flags):
        items={name:changes(series,t,.001 if name.endswith("_m") else .1) for name,series in others.items()}
        report.append(dict(utc=datetime.fromtimestamp(t,timezone.utc).isoformat(),epoch=t,
                           discharge_change_m3s=tested[t],nearby_changes=items))
    return discharge,flags,dict(screen=counts,flags=report)


def trajectories(folder,values):
    report=json.loads((folder/"receipt.json").read_text())
    groups=defaultdict(list)
    for stamp,spec in report["runs"].items():
        if "excluded" in spec:
            continue
        f=folder/(stamp+".npz")
        assert digest(f)==spec["sha256"]
        with np.load(f,allow_pickle=False) as packet:
            axis=packet["times"]
            obs=np.array([values.get(int(t),np.nan) for t in axis])
            for label,mask in windows(axis,obs,int(stamp),spec):
                if label not in ("day1","full"):
                    continue
                models={k[len("measured_"):]:packet[k] for k in packet.files if k.startswith("measured_")}
                models["hold"]=packet["hold"]
                groups[label].append((axis[mask],{k:q[mask]-obs[mask] for k,q in models.items()}))
    return groups


def ranked(times,residual):
    stamps,indices=np.unique(times,return_inverse=True)
    weight=np.bincount(indices,weights=residual**2)
    order=np.argsort(-weight,kind="stable")
    worst=int(stamps[order[0]])
    return worst,dict(worst=worst,reused=int((times==worst).sum()),
                      one_fraction=float(weight[order[0]]/weight.sum()),
                      top_five_fraction=float(weight[order[:5]].sum()/weight.sum()))


def evaluate(groups,flags):
    for label,pairs in groups.items():
        timestamps=np.concatenate([r[0] for r in pairs])
        residual={k:np.concatenate([item[k] for _,item in pairs]) for k in pairs[0][1]}
        reference=ranked(timestamps,residual["hold"])[0]
        for key,r in residual.items():
            worst,stats=ranked(timestamps,r)
            for panel,mask in (("raw",np.ones(len(timestamps),bool)),("one_time",timestamps!=reference),
                               ("trace",~np.isin(timestamps,list(flags)))):
                x=r[mask]
                yield dict(period=label,panel=panel,model=key,pairs=len(x),unique=len(set(timestamps[mask])),
                           omitted=len(r)-len(x),flagged_worst=worst in flags,**stats,
                           rmse=float(np.sqrt(np.mean(x*x))),mae=float(np.mean(abs(x))),
                           median=float(np.median(abs(x))),p95=float(np.quantile(abs(x),.95)))


def main():
    p=argparse.ArgumentParser(description=__doc__)
    for key in ("trajectories","summary","store","destination"):
        p.add_argument(key,type=Path)
    args=p.parse_args()
    args.destination.mkdir()
    with closing(contest._read_only(args.store.resolve())) as db:
        values,flags,info=context(db)
    rows=list(evaluate(trajectories(args.trajectories,values),flags))
    with args.summary.open() as f:
        old={(r["block"],r["method"]):float(r["rmse"]) for r in csv.DictReader(f) if r["panel"]=="measured"}
    for row in rows:
        if row["panel"]=="raw":
            assert abs(row["rmse"]-old[row["period"],row["model"]])<1.e-9
    with (args.destination/"stress.csv").open("x",newline="") as f:
        writer=csv.DictWriter(f,fieldnames=rows[0],lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    (args.destination/"screen.json").write_text(json.dumps(info,allow_nan=False,indent=2)+"\n")
    print(info["screen"],len(rows))


if __name__=="__main__":
    main()
