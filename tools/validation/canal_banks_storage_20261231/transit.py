"""Six held HBP windows. Snapshot predictions before touching later CLC records."""
import argparse
import json
from pathlib import Path
import sys
import time

import numpy as np

HERE=Path(__file__).resolve().parent
GATE=HERE.parent/"canal_banks_gate_20261231"
sys.path.insert(0,str(GATE))
from inlet import (CASES, SITE, COORD, SENSORS, BANDS, cdec, metadata, get, digest, url,
                   check, read, save, sha, water, readings)
from archived_gauge import measured
from seasonal import PACK, trusted
from simple import anchors, LEADS
from turnover import response
from compare import paired, combine
from compare_pumps import metric
from evidence import describe
from pulse import transfer, periodic, historical


def capture(base,target):
    """For use only after completing the genuinely upstream-blind replays."""
    record=read(HERE/"prediction.json")
    check(sha(base/"sealed.json")==record["original"],"unexpected control")
    target.mkdir(mode=0o700,exist_ok=False)
    raw,header=get(metadata(SITE))
    check(all(f"{v:.6f}".encode() in raw for v in COORD),"station changed")
    with (target/"header.html").open("xb") as f:
        f.write(raw)
    sources={}
    for key,item in read(base/"sealed.json")["cases"].items():
        a,b=item["source"]["issue"],item["source"]["end"]
        data,series=get(url(SITE,a,b))
        rows=[r for r in json.loads(data) if a<=cdec.to_utc(r["date"])<=b and
              SENSORS[r["SENSOR_NUM"]]=="ec"]
        file=target/(key+".json")
        save(file,rows)
        sources[key]=dict(response=series,first=a,last=b,digest=sha(file),rows=len(rows))
        print(key,len(rows))
    save(target/"receipt.json",dict(station=header,sources=sources,
                                    earlier=sha(HERE/"prediction.json")))


def diagnostic(folder,key,times):
    report=read(folder/"receipt.json")
    raw=(folder/"header.html").read_bytes()
    check(digest(raw)==report["station"]["sha256"] and report["station"]["url"]==metadata(SITE)
          and report["earlier"]==sha(HERE/"prediction.json"),"changed source")
    source=report["sources"][key]
    a,b=source["first"],source["last"]
    check(sha(folder/(key+".json"))==source["digest"] and source["response"]["url"]==url(SITE,a,b)
          and source["response"]["acquired"]>=read(HERE/"prediction.json")["sealed"],
          "wrong comparison order")
    t=np.arange(a,b+1,3600)
    seen=set()
    values=np.full(len(t),np.nan)
    lo,hi,unit=BANDS["ec"]
    for r in read(folder/(key+".json")):
        when=cdec.to_utc(r["date"])
        check(when in t and when not in seen and r["stationId"]==SITE and r["units"]==unit
              and r["SENSOR_NUM"]==100 and r["durCode"]=="H","invalid observation")
        seen.add(when)
        x=r["value"]
        if (x is not None and np.isfinite(x) and lo<=x<=hi and not (r.get("dataFlag") or "").strip()
                and r.get("obsDate") and cdec.to_utc(r["obsDate"])==when):
            values[(when-a)//3600]=x
    return historical(t,values,times)


def rows(base,gate,key):
    prior=gate/"HBP-prior"
    constants,meta=anchors(key,base,gate/"CLC",prior,read(prior/"receipt.json"))
    check(all(np.isfinite(v) for v in constants.values()) and meta["last_age_h"]<=12,"missing control")
    return constants


def predict(salt,base,gate,out,key,observed=None):
    constants=rows(base,gate,key)
    c,old=readings(base,gate/"CLC",key)
    cache="hypothesis/"+key+"/"+key+".cache"
    expected=read(PACK)[cache]["sha256"]
    check(expected==read(base/"sealed.json")["cases"][key]["source"]["salt"],"changed cache")
    w,_,g,i,last,_,clock=trusted(salt/key/(key+".cache"),expected)[:7]
    check(old[-1]+3600==clock[i],"changed origin")
    v,q,b,_=water(g,w,i,last)
    t=clock[i:last+1]
    mode="prediction" if observed is None else "diagnostic"
    if observed is None:
        sources=dict(fixed=np.full(len(q),constants["inlet_mean"]),
                     cycle=periodic(c["ec"],(t[1:]-t[0])/3600))
    else:
        sources={"observed":diagnostic(observed,key,t[1:])}
    arrays={}
    balances={}
    with np.load(base/(key+".npz"),allow_pickle=False) as sealed:
        for start in ("pump_last","pump_mean"):
            origin=constants[start]
            for stages in (1,2):
                fixed,_=response(v,q,b,stages)
                for label,inlet in sources.items():
                    name=f"{start}_{label}_{stages}"
                    y,balances[name]=transfer(v,q,b,inlet,origin,stages)
                    if label=="fixed":
                        np.testing.assert_allclose(y,origin+fixed*(constants["inlet_mean"]-origin),
                                                   rtol=0.,atol=1.e-9)
                    for s in (6,7):
                        left=sealed[f"s{s}_departure"]
                        arr=np.interp(left,t,y,left=np.nan,right=np.nan)
                        check(not np.any(np.isfinite(arr)&~np.isfinite(left)),"unsupported route")
                        arrays[f"s{s}_{name}"]=arr
    target=out/(key+".npz")
    with target.open("xb") as f:
        np.savez_compressed(f,**arrays)
    save(out/(key+".json"),dict(sha256=sha(target),balances=balances,mode=mode,key=key,
                              script=sha(Path(__file__)),operator=sha(HERE/"pulse.py")))
    print(key,mode,min(x["steps"]/x["expected"] for x in balances.values()),flush=True)


def seal(base,gate,out,observed=None):
    mode="prediction" if observed is None else "diagnostic"
    cases={k:read(out/(k+".json")) for k in CASES}
    for key,row in cases.items():
        check(row["key"]==key and row["mode"]==mode and sha(out/(key+".npz"))==row["sha256"]
              and row["script"]==sha(Path(__file__)) and row["operator"]==sha(HERE/"pulse.py"),
              "untrusted experiment")
    check(read(gate/"CLC"/"receipt.json")==read(GATE/"proof.json")["captures"] and
          read(gate/"HBP-prior"/"receipt.json")==read(GATE/"simple.json")["inputs"],"changed prior")
    save(out/"lock.json",dict(cases=cases,sealed=int(np.ceil(time.time())),mode=mode,
         observed=read(observed/"receipt.json") if observed is not None else None,
         controls=sha(GATE/"simple.json"),original=sha(base/"sealed.json")))


def score(base,gate,out,report):
    proof=read(out/"lock.json")
    errors={}
    stats={}
    bands={}
    for key,times,obs,_ in measured(base,base/"CDEC-01"):
        constants=rows(base,gate,key)
        candidate=out/(key+".npz")
        branch=gate/"branches"/(key+".npz")
        check(sha(candidate)==proof["cases"][key]["sha256"] and
              sha(branch)==read(GATE/"proof.json")["products"][key]["sha256"],"changed forecast")
        with (np.load(branch,allow_pickle=False) as prior,np.load(candidate,allow_pickle=False) as data):
            target=obs["ec"]
            for name in data.files:
                c=data[name]
                controls={k:np.full(len(times),val) for k,val in constants.items()}
                controls["adjusted"]=prior[name[:2]+"_ec_direct_time"]
                for opponent,x in controls.items():
                    pair=dict(channels=x,pool=c)
                    result,err=paired(target,pair,"ec")
                    label=(name,opponent)
                    errors.setdefault(label,{})[key]=err
                    stats.setdefault(label,{})[key]=result
                valid=np.isfinite(c)&np.isfinite(target)
                for a,b in LEADS:
                    sl=slice(a-1,b)
                    layer=bands.setdefault(name,{}).setdefault(f"{a}-{b}",{})
                    for method,trace in dict(**controls,candidate=c).items():
                        layer.setdefault(method,[]).append((trace-target)[sl][valid[sl]])
    summary={}
    for (name,control),group in stats.items():
        report_one=describe(combine(group,errors[(name,control)]))
        item=summary.setdefault(name,dict(controls={}))
        item["controls"][control]=dict(passes=report_one["passes"],wins=report_one["starts_won"],
                                      days=report_one["blocks_won"],blocks=report_one["blocks"],
                                      scores=report_one["eligible_scores"]["control"])
        if control=="pump_last":
            item["eligible"]=report_one["eligible"]
            for label in ("summer","fall","eligible_scores","all_starts"):
                item[label]=report_one[label]["candidate"]
            item["starts"]={d:r["all_hours"]["pool"] for d,r in group.items()}
            item["leads"]={k:{n:metric(np.concatenate(v)) for n,v in methods.items()}
                           for k,methods in bands[name].items()}
    for name,row in summary.items():
        outcome=[v["passes"] for v in row["controls"].values()]
        row["passes_all"]=all(outcome) if None not in outcome else None
        if name.startswith("s6"):
            print(name,row["all_starts"].get("rms"),row["controls"]["pump_last"]["wins"],row["passes_all"])
    save(report,dict(**proof,results=summary))


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("op",choices=("capture","predict","seal","score"))
    parser.add_argument("args",type=Path,nargs="+")
    parser.add_argument("--key",choices=tuple(CASES))
    parser.add_argument("--observed",type=Path)
    opts=parser.parse_args()
    if opts.op=="predict":
        predict(*opts.args,opts.key,opts.observed)
    elif opts.op=="capture":
        capture(*opts.args)
    elif opts.op=="seal":
        seal(*opts.args,opts.observed)
    else:
        score(*opts.args)
