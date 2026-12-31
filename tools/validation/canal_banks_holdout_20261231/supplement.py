"""Independent 06 UTC HBP conductance trial. Never amend the parent issue or ledger."""
import argparse
from datetime import datetime
import gzip
import json
import math
from pathlib import Path
import sys
import time

import numpy as np

HERE=Path(__file__).resolve().parent
PRIOR=HERE.parent/"canal_pump_views_20261231"
sys.path.insert(0,str(PRIOR))
from fdmr_adapters import cdec
from fdmr_runner import canals
from fdmr_runner.native import Cycle
from measurements import check,digest,get,save
from pump_archive import CLOCK,END,START,BANDS,metadata,read
from pumps import columns,feed,lag,manifest
from verify import locked,trial

SITE="CLC"
COORD=(-121.5574,37.8298)
CUTOFF=int(datetime.fromisoformat("2026-12-31T00:15+00:00").timestamp())
HOURS=3600*(CUTOFF//3600+np.arange(-24,1))
SOURCE=(f"{cdec.BASE}?Stations={SITE}&SensorNums=100&dur_code=H&Start={cdec.day(int(HOURS[0]))}"
        f"&End={cdec.end_day(int(HOURS[-1]))}")
ORIGINAL="5acd979f3c7bfe876cf3b1352d8335bc6cfb17a696ce4d8e7803ae4239d5acb2"


def sha(f):
    return digest(f.read_bytes())


def capture(folder):
    check(CUTOFF<time.time()<START,"late or early capture")
    folder.mkdir(mode=0o700,exist_ok=False)
    raw,header=get(metadata(SITE))
    check(all(f"{v:.6f}".encode() in raw for v in COORD),"station")
    with (folder/"station.html.gz").open("xb") as f:
        f.write(gzip.compress(raw,mtime=0))
    payload,series=get(SOURCE)
    rows=[x for x in json.loads(payload) if cdec.to_utc(x["date"]) in HOURS]
    save(folder/"CLC.json",rows)
    at=math.ceil(time.time())
    check(at<START,"too late to freeze inlet")
    save(folder/"capture.json",dict(station=header,series=series,saved_at=at,kept=len(rows),
                                   readings=sha(folder/"CLC.json")))


def observed(folder):
    meta=read(folder/"capture.json")
    header=gzip.decompress((folder/"station.html.gz").read_bytes())
    check(digest(header)==meta["station"]["sha256"] and all(f"{v:.6f}".encode() in header for v in COORD)
          and meta["station"]["url"]==metadata(SITE),"wrong meter")
    check(CUTOFF<=meta["series"]["acquired"]<=meta["saved_at"]<START
          and meta["series"]["url"]==SOURCE and meta["readings"]==sha(folder/"CLC.json"),
          "ineligible source")
    seen=set()
    x=np.full(25,np.nan)
    lo,hi,unit=BANDS["ec"]
    for row in read(folder/"CLC.json"):
        t=cdec.to_utc(row["date"])
        check(row["stationId"]==SITE and row["SENSOR_NUM"]==100 and row["units"]==unit and
              row["durCode"]=="H" and t in HOURS and t<CUTOFF and t not in seen,"invalid CLC row")
        seen.add(t)
        value=row["value"]
        if (value is not None and np.isfinite(value) and lo<=value<=hi and
                not (row.get("dataFlag") or "").strip() and row.get("obsDate") and
                cdec.to_utc(row["obsDate"])==t):
            x[(t-HOURS[0])//3600]=value
    check(np.isfinite(x).sum()>=18,"insufficient inlet coverage")
    return x


def sources():
    return dict(algorithm=sha(Path(__file__)),prior=sha(PRIOR/"pump-lock.json"),
                procedure=sha(HERE.parent/"canal_banks_gate_20261231"/"proof.json"))


def inputs(base,cycle,folder):
    original,detail=locked(base)
    check(sources()["prior"]==ORIGINAL,"unknown pump record")
    c=Cycle(cycle/"versions/ours")
    check(manifest(c)==detail["archive"][1],"different donor files")
    delta=c.reaches["delta"]
    check(datetime.fromisoformat(delta.entry["now"].replace("Z","+00:00")).timestamp()==CUTOFF,
          "wrong source clock")
    _,ids=canals._intake(delta.geometry,"swp")
    check([delta.geometry["elements"][j]["id"] for j in ids]==[82,217,232],"different intake")
    times,rows=columns(delta,"quality",{"ec":ids},CUTOFF)
    ix=np.searchsorted(times,HOURS)
    np.testing.assert_array_equal(times[ix],HOURS)
    model=rows["ec"][ix].mean(axis=1)
    x=observed(folder)
    accepted=np.isfinite(x)&np.isfinite(model)
    check(accepted.sum()>=18,"insufficient matched data")
    offset=float((x-model)[accepted].mean())
    mean=float(x[accepted].mean())
    t,pumping,_,_=feed(delta,"swp",END,alternatives=False)
    points={}
    for p in original["sites"]["HBP"]["points"]:
        key=str(p["segment"])
        departures=lag(t,pumping,p["volume_m3"],CLOCK)
        check(np.isfinite(departures).all() and (departures>CUTOFF).all(),"unmatched source clock")
        other=p["predictions"]["ec"]
        corrected=np.array(other["channels"],float)+offset
        check(corrected.shape==CLOCK.shape and np.isfinite(corrected).all()
              and np.min(corrected)>=BANDS["ec"][0] and np.max(corrected)<=BANDS["ec"][1],
              "invalid corrected EC")
        check(sorted(other)==["channels","persistence","pool","reference"] and
              all(np.isfinite(np.asarray(v,float)).all() for v in other.values()),"incomplete controls")
        points[key]=corrected.tolist()
    check(sorted(points)==["6","7"],"location")
    return dict(start=START,end=END,clock=CLOCK.tolist(),points=points,mean=mean,delta=offset),dict(
        source=read(folder/"capture.json"),raw=sha(folder/"capture.json"),cutoff=CUTOFF,
        paired=int(accepted.sum()),first=int(HOURS[0]),last=int(HOURS[-1]),support=len(CLOCK),
        parent=detail["forecast_sha256"],sources=sources(),nominal=START,end=END)


def issue(base,cycle,folder,out,*,verify=False):
    estimates,proof=inputs(base,cycle,folder)
    file=out/"predictions.json"
    seal=HERE/"sealed.json"
    if verify:
        archived=read(seal)
        check(read(file)==estimates and sha(file)==archived.pop("estimates"),"changed estimate")
        check(proof["source"]["saved_at"]<=archived.pop("locked_at")<START and archived==proof,
              "different trial")
    else:
        check(time.time()<START,"new issue prohibited")
        out.mkdir(mode=0o700,exist_ok=False)
        save(file,estimates)
        at=math.ceil(time.time())
        check(proof["source"]["saved_at"]<=at<START,"late lock")
        save(seal,dict(**proof,locked_at=at,estimates=sha(file)))
    print(sha(file),sha(seal),read(seal)["locked_at"],proof["paired"])


def score(base,out,verification,destination):
    """Consume the first valid readings from the existing per-hour station ledger."""
    original,parent=locked(base)
    proof=read(HERE/"sealed.json")
    check(proof["locked_at"]<START and proof["sources"]==sources() and
          sha(out/"predictions.json")==proof["estimates"],"failed seal")
    data=read(out/"predictions.json")
    np.testing.assert_array_equal(data["clock"],CLOCK)
    summary=read(verification/"score.json")
    check(summary["issue"]==parent["forecast_sha256"]==proof["parent"],"incorrect ledger")
    readings=read(verification/"ledger.json")["HBP"]["ec"]["initial"]
    x=np.full(len(CLOCK),np.nan)
    for when,row in readings.items():
        t=int(when)
        check(t in CLOCK and START<t<=row["saved_at"]<=summary["latest_capture"],"bad vintage")
        x[(t-START)//3600-1]=row["value"]
    all_scores={}
    complete=summary["latest_capture"]>=END
    flags=[]
    for p in original["sites"]["HBP"]["points"]:
        key=str(p["segment"])
        y=np.asarray(data["points"][key])
        controls=dict(**p["predictions"]["ec"],inlet_mean=np.full(len(y),data["mean"]))
        comparisons={name:trial(x,np.asarray(a,float),y,complete) for name,a in controls.items()}
        all_scores[key]=comparisons
        flags.extend(v["improves"] for v in comparisons.values())
    save(destination,dict(trial=proof["estimates"],parent_score=sha(verification/"score.json"),
           records=sha(verification/"ledger.json"),latest=summary["latest_capture"],horizon_elapsed=complete,
           observed=len(readings),results=all_scores,all_pass=all(flags) if None not in flags else None))
    print("HBP observations",len(readings),"full window",complete)


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode",choices=("capture","issue","verify","score"))
    parser.add_argument("paths",type=Path,nargs="+")
    a=parser.parse_args()
    if a.mode=="capture":
        capture(*a.paths)
    elif a.mode=="score":
        score(*a.paths)
    else:
        issue(*a.paths,verify=a.mode=="verify")
