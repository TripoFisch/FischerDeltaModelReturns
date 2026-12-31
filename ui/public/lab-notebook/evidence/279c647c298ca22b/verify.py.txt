"""Score a sealed issue against provisional DWR meters on exact paired hours."""
import argparse
from pathlib import Path
import time

import numpy as np

from compare_pumps import metric
from issue import HERE, sources
from measurements import check, digest, save
from pump_archive import BANDS, CLOCK, END, SITES, START, inspect_snapshot, read


def locked(folder):
    proof = read(HERE/"pump-lock.json")
    check(proof["initial"]<=proof["locked_at"]<START and sources()==proof["code"],"invalid seal")
    file=folder/"predictions.json"
    check(digest(file.read_bytes())==proof["forecast_sha256"],"changed prediction")
    data=read(file)
    check(data["start"]==START and data["end"]==END and sorted(data["sites"])==sorted(SITES),
          "wrong trial")
    np.testing.assert_array_equal(data["hours"],CLOCK)
    return data,proof


def observations(snapshots,site,key):
    chosen,changes,latest,invalid = {},[],{},set()
    for at,items,rejected in snapshots:
        invalid.update(rejected[site][key])
        for t,v in items[site][key].items():
            check(START<t<=min(at,END),"ineligible observation")
            if t not in chosen:
                chosen[t]=dict(value=v,saved_at=at)
            elif latest[t]!=v:
                changes.append(dict(time=t,previous=latest[t],revised=v,saved_at=at))
            latest[t]=v
    x=np.asarray([chosen.get(int(t),{}).get("value",np.nan) for t in CLOCK])
    return x,dict(initial=chosen,revisions=changes,rejected=sorted(invalid))


def trial(obs, reference, candidate, complete):
    valid = np.isfinite(obs)&np.isfinite(reference)&np.isfinite(candidate)
    daily = []
    for d in range(len(obs)//24):
        a=slice(d*24,(d+1)*24)
        ok=valid[a]
        daily.append(dict(day=d+1,reference=metric((reference[a]-obs[a])[ok]),
                          candidate=metric((candidate[a]-obs[a])[ok])))
    n=int(valid.sum())
    base,alt = [metric((p-obs)[valid]) for p in (reference,candidate)]
    blocks=[v for v in daily if v["candidate"]["samples"]>=18]
    wins=sum(v["candidate"]["rms"]<v["reference"]["rms"] for v in blocks)
    supported=complete and n>=.80*len(obs) and len(blocks)>0
    success=(alt["rms"]<base["rms"] and abs(alt["bias"])<abs(base["bias"])
             and wins>len(blocks)/2) if supported else None
    return dict(matched=n,observed=int(np.isfinite(obs).sum()),expected=len(obs),
                full_days=len(blocks),better_days=wins,reference=base,candidate=alt,
                improves=success,days=daily)


def comparisons(obs,forecasts,complete):
    estimates={k:np.asarray(v,float) for k,v in forecasts.items()}
    check(all(x.shape==obs.shape for x in estimates.values()),"mismatched time axis")
    result={}
    for key in sorted(estimates):
        if key=="reference":
            continue
        other = "reference" if key=="channels" else "channels"
        a,b = (key,other) if key!="persistence" else (other,key)
        result[a+"_vs_"+b] = trial(obs, estimates[b], estimates[a], complete)
    unmatched={k:int((~np.isfinite(v)).sum()) for k,v in estimates.items()}
    return dict(missing_predictions=unmatched,comparisons=result)


def score(folder,archive,output):
    issued,proof=locked(folder)
    check(proof["prior"]==digest((archive/"initial"/"capture.json").read_bytes()), "changed prior")
    stamps,events=[],[]
    for file in sorted(archive.glob("*/capture.json")):
        meta,rows,invalid=inspect_snapshot(file.parent)
        if meta["prior"]:
            check(file.parent.name=="initial","multiple initial readings")
            continue
        events.append((meta["saved_at"],rows,invalid))
        stamps.append(dict(snapshot=file.parent.name,hash=digest(file.read_bytes()),saved=meta["saved_at"]))
    check(len(set(t for t,_,_ in events))==len(events),"ambiguous vintage")
    events.sort(key=lambda e:e[0])
    last=events[-1][0] if events else proof["initial"]
    output.mkdir(mode=0o700,exist_ok=False)
    log,stations={},{}
    for site,record in issued["sites"].items():
        log[site]={}
        sensors={}
        for field in BANDS:
            sensors[field],log[site][field]=observations(events,site,field)
        stations[site]=[]
        for p in record["points"]:
            rows={k:comparisons(sensors[k],p["predictions"][k],last>=END) for k in BANDS}
            both={}
            for key in rows["ec"]["comparisons"]:
                flags=[v["comparisons"][key]["improves"] for v in rows.values()]
                both[key]=all(flags) if None not in flags else None
            stations[site].append(dict(segment=p["segment"],quantities=rows,lower_both=both))
        print(site,{f:int(np.isfinite(x).sum()) for f,x in sensors.items()})
    save(output/"ledger.json",log)
    save(output/"score.json",dict(completed=int(time.time()),latest_capture=last,
         horizon_elapsed=last>=END,issue=proof["forecast_sha256"],snapshots=stamps,stations=stations))


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    for key in ("trial","archive","output"):
        parser.add_argument(key,type=Path)
    args=parser.parse_args()
    score(args.trial,args.archive,args.output)
