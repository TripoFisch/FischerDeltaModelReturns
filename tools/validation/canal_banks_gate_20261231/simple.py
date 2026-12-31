"""Test whether the already chosen channel prediction beats observed constants."""
import argparse
import gzip
import json
from pathlib import Path
import time

import numpy as np

from inlet import (CASES, HERE, SENSORS, BANDS, cdec, check, digest, get, issue, metadata,
                   read, readings, save, sha, url)
from archived_gauge import measured
from compare import combine, paired
from compare_pumps import metric
from evidence import describe
from pump_archive import SITES

LEADS=((1,24),(25,120),(121,168),(169,336))


def capture(base,directory):
    proof=issue(base)
    directory.mkdir(mode=0o700,exist_ok=False)
    raw,meta=get(metadata("HBP"))
    check(all(f"{v:.6f}".encode() in raw for v in SITES["HBP"][:2]),"station")
    with (directory/"station.html.gz").open("xb") as f:
        f.write(gzip.compress(raw,mtime=0))
    receipts={}
    for key in CASES:
        start=proof["cases"][key]["source"]["issue"]
        a,b=start-25*3600,start-3600
        data,source=get(url("HBP",a,b))
        rows=[r for r in json.loads(data) if a<=cdec.to_utc(r["date"])<=b and
              SENSORS[r["SENSOR_NUM"]]=="ec"]
        file=directory/(key+".json")
        save(file,rows)
        receipts[key]=dict(source=source,digest=sha(file),kept=len(rows),start=a,end=b,issue=start)
        print(key,len(rows))
    save(directory/"receipt.json",dict(station=meta,records=receipts,model=sha(HERE/"scores.json"),
         saved_at=int(np.ceil(time.time()))))


def anchors(key,base,inlet,previous,receipt):
    values,clock=readings(base,inlet,key)
    group=receipt["records"][key]
    meta=receipt["station"]
    raw=gzip.decompress((previous/"station.html.gz").read_bytes())
    check(digest(raw)==meta["sha256"] and meta["url"]==metadata("HBP") and
          all(f"{v:.6f}".encode() in raw for v in SITES["HBP"][:2]),"station changed")
    check(group["source"]["url"]==url("HBP",int(clock[0]),int(clock[-1])) and
          group["issue"]==clock[-1]+3600 and sha(previous/(key+".json"))==group["digest"],
          "changed HBP control")
    old=np.full(25,np.nan)
    seen=set()
    lo,hi,unit=BANDS["ec"]
    for r in read(previous/(key+".json")):
        t=cdec.to_utc(r["date"])
        check(t in clock and t<group["issue"] and r["stationId"]=="HBP" and r["durCode"]=="H"
              and r["SENSOR_NUM"]==100 and t not in seen and r["units"]==unit,"invalid HBP")
        seen.add(t)
        x=r["value"]
        if (x is not None and np.isfinite(x) and lo<=x<=hi and not (r.get("dataFlag") or "").strip()
                and r.get("obsDate") and cdec.to_utc(r["obsDate"])==t):
            old[(t-clock[0])//3600]=x
    good=np.flatnonzero(np.isfinite(old))
    return dict(inlet_mean=float(np.nanmean(values["ec"])) if np.isfinite(values["ec"]).sum()>=18 else np.nan,
                pump_mean=float(np.nanmean(old)) if len(good)>=18 else np.nan,
                pump_last=float(old[good[-1]]) if len(good) and good[-1]>=13 else np.nan),dict(
                    available=len(good),last_age_h=int(25-good[-1]) if len(good) else None)


def compare(base,inlet,previous,dest):
    receipt=read(previous/"receipt.json")
    proof=read(HERE/"proof.json")
    frozen=read(HERE/"scores.json")
    check(receipt["model"]==sha(HERE/"scores.json") and frozen["seal"]==sha(HERE/"proof.json")
          and read(inlet/"receipt.json")==proof["captures"],"changed trial")
    original=read(HERE.parent/"canal_banks_seasons_20261231"/"comparison.json")
    check(read(base/"CDEC-01"/"sources.json")==original["sources"],"different target vintage")
    pairs={}
    traces={}
    detail={}
    strata={}
    for key,clock,rows,_ in measured(base,base/"CDEC-01"):
        constants,detail[key]=anchors(key,base,inlet,previous,receipt)
        print(key,detail[key])
        branch=inlet.parent/"branches"/(key+".npz")
        check(sha(branch)==proof["products"][key]["sha256"],"changed inlet arm")
        with (np.load(base/(key+".npz"),allow_pickle=False) as initial,
              np.load(branch,allow_pickle=False) as corrected):
            np.testing.assert_array_equal(clock,initial["hourly"])
            obs=rows["ec"]
            for segment in (6,7):
                candidate=corrected[f"s{segment}_ec_direct_time"]
                controls={k:np.full(len(clock),x) for k,x in constants.items()}
                controls["channels"]=initial[f"s{segment}_ec_channels"]
                for name,control in controls.items():
                    label=f"s{segment}_{name}"
                    stats,errors=paired(obs,dict(channels=control,pool=candidate),"ec")
                    stats.pop("days")
                    stats.pop("no_spikes")
                    pairs.setdefault(label,{})[key]=stats
                    traces.setdefault(label,{})[key]=errors
                    common=np.isfinite(obs)&np.isfinite(control)&np.isfinite(candidate)
                    for a,b in LEADS:
                        window=slice(a-1,b)
                        mask=common[window]
                        data=strata.setdefault(label,{}).setdefault(f"{a}-{b}",{})
                        for tag,x in (("control",control),("candidate",candidate)):
                            data.setdefault(tag,[]).append((x-obs)[window][mask])
    results={}
    for label,stats in pairs.items():
        result=describe(combine(stats,traces[label]))
        leads={k:{arm:metric(np.concatenate(v)) for arm,v in rows.items()}
               for k,rows in strata[label].items()}
        results[label]=dict(summary=result,leads=leads,starts=describe(stats))
        print(label,[v.get("rms") for v in result["eligible_scores"].values()],
              result["starts_won"],result["blocks_won"],result["passes"])
    save(dest,dict(code=sha(Path(__file__)),inputs=receipt,coverage=detail,results=results))


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("mode",choices=("capture","compare"))
    p.add_argument("paths",type=Path,nargs="+")
    a=p.parse_args()
    if a.mode=="capture":
        capture(*a.paths)
    else:
        compare(*a.paths)
