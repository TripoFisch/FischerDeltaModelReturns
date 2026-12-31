"""Obtain CLC strictly before each historical start. No HBP readings enter these branches."""
import argparse
import gzip
import json
from pathlib import Path
import sys
import time

import numpy as np

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/"canal_banks_seasons_20261231"))
from seasonal import CASES,NAMES,POOL,pairing,read,sha
from archived_gauge import issue
from fdmr_adapters import cdec
from measurements import SENSORS,check,digest,get,save
from memory import pass_water
from pump_archive import BANDS,metadata,url
from turnover import response,offsets

SITE="CLC"
COORD=(-121.5574,37.8298)
WEIGHTS=("time","volume")
BRANCHES=("direct","mixed","serial")


def capture(base,archive):
    proof=issue(base)
    archive.mkdir(mode=0o700,exist_ok=False)
    raw,header=get(metadata(SITE))
    check(all(f"{v:.6f}".encode() in raw for v in COORD),"unexpected station")
    with (archive/"CLC.html.gz").open("xb") as f:
        f.write(gzip.compress(raw,mtime=0))
    receipts={}
    for key in CASES:
        start=proof["cases"][key]["source"]["issue"]
        a,b=start-25*3600,start-3600
        raw,meta=get(url(SITE,a,b))
        rows=[r for r in json.loads(raw) if a<=cdec.to_utc(r["date"])<=b]
        f=archive/(key+".json")
        save(f,rows)
        receipts[key]=dict(source=meta,stored=sha(f),kept=len(rows),start=a,end=b,issue=start)
        print(key,len(rows))
    save(archive/"receipt.json",dict(station=SITE,header=header,records=receipts,
         saved_at=int(np.ceil(time.time())),control=sha(base/"sealed.json")))


def readings(base,archive,key):
    meta=read(archive/"receipt.json")
    head=gzip.decompress((archive/"CLC.html.gz").read_bytes())
    check(digest(head)==meta["header"]["sha256"] and meta["header"]["url"]==metadata(SITE)
          and all(f"{v:.6f}".encode() in head for v in COORD),"station mismatch")
    lock=issue(base)
    row=meta["records"][key]
    start=lock["cases"][key]["source"]["issue"]
    clock=np.arange(start-25*3600,start,3600)
    check(row["source"]["url"]==url(SITE,int(clock[0]),int(clock[-1]))
          and sha(archive/(key+".json"))==row["stored"] and meta["control"]==sha(base/"sealed.json"),
          "changed inlet series or control")
    values={k:np.full(25,np.nan) for k in BANDS}
    seen=set()
    for r in read(archive/(key+".json")):
        t=cdec.to_utc(r["date"])
        k=SENSORS[r["SENSOR_NUM"]]
        lo,hi,unit=BANDS[k]
        check(t in clock and t<start and r["stationId"]==SITE and r["durCode"]=="H"
              and (k,t) not in seen and r["units"]==unit,"ineligible inlet measurement")
        seen.add((k,t))
        x=r["value"]
        if (x is not None and np.isfinite(x) and lo<=x<=hi and not (r.get("dataFlag") or "").strip()
                and r.get("obsDate") and cdec.to_utc(r["obsDate"])==t):
            values[k][(t-clock[0])//3600]=x
    return values,clock


def water(g,w,start,last):
    p=g.pool_names.index(POOL)
    j,=np.flatnonzero(g.net.open_pool==p)
    v=w.pool_volume[start:last+1,p].astype(float)
    gate=np.maximum(0.,w.opening_flow[start-11:last+1,j].astype(float))*g.dt
    check(g.dt==300 and len(gate)==len(v)+11,"missing flow history")
    prior=gate[:300].reshape((25,12)).sum(axis=1)
    other=np.maximum(0.,w.qext[start+1:last+1,(g.qext_pool)&(g.qext_at==p)].astype(float))
    return v,gate[12:],other.sum(axis=1)*g.dt,prior


def estimate(salt,heat,base,archive,out,key):
    state,hot,proof=pairing(salt,heat,key)
    measurements,clock=readings(base,archive,key)
    w,_,g,i,last,_,t,_,_,prior,_=state
    _,_,_,_,hg,hw,_,ht=hot
    start=i-300
    check(start>=12 and len(prior)==301,"incomplete prior")
    np.testing.assert_array_equal(clock,t[start:i:12])
    np.testing.assert_array_equal(clock,ht[start:i:12])
    ids=[g.channel_ids.index(k) for k in NAMES]
    temp,_,budget=pass_water(hot,1,i)
    controls={"ec":prior[:-1:12,ids].mean(axis=1),
              "temperature":temp[start//3:i//3:4][:,ids].astype(float).mean(axis=1)}
    fields={"ec":(g,w),"temperature":(hg,hw)}
    report={}
    arrays={}
    with np.load(base/(key+".npz"),allow_pickle=False) as f:
        for field,(grid,flow) in fields.items():
            v,entry,other,q=water(grid,flow,start,last)
            biases=offsets(measurements[field],controls[field],q)
            evidence={}
            for j,label in enumerate(BRANCHES):
                if j:
                    fraction,evidence[label]=response(v,entry,other,j)
                else:
                    fraction=np.ones(len(v))
                original="channels" if j==0 else "pool"
                for seg in (6,7):
                    departure=f[f"s{seg}_departure"]
                    response_at_source=np.interp(departure,t[start:last+1],fraction,left=np.nan,right=np.nan)
                    source=f[f"s{seg}_{field}_{original}"]
                    np.testing.assert_array_equal(np.isfinite(source),np.isfinite(response_at_source))
                    for weight in WEIGHTS:
                        change=biases[weight]
                        estimates=(source+response_at_source*change if change is not None
                                   else np.full_like(source,np.nan))
                        lo,hi,_=BANDS[field]
                        estimates[(estimates<lo)|(estimates>hi)]=np.nan
                        arrays[f"s{seg}_{field}_{label}_{weight}"]=estimates
            report[field]=dict(offsets=biases,budgets=evidence)
    dest=out/(key+".npz")
    with dest.open("xb") as f:
        np.savez_compressed(f,**arrays)
    save(out/(key+".json"),dict(key=key,fields=report,sha256=sha(dest),source=proof,
         heat_budget=budget["relative_error"],code=sha(Path(__file__)),operator=sha(HERE/"turnover.py")))
    print(key,{k:r["offsets"] for k,r in report.items()},flush=True)


def seal(base,archive,out):
    proof=issue(base)
    products={}
    for key in CASES:
        row=read(out/(key+".json"))
        check(row["key"]==key and row["source"]==proof["cases"][key]["source"] and
              row["code"]==sha(Path(__file__)) and row["operator"]==sha(HERE/"turnover.py") and
              row["sha256"]==sha(out/(key+".npz")),"trial mismatch")
        products[key]=row
    save(out/"proof.json",dict(controls=sha(base/"sealed.json"),captures=read(archive/"receipt.json"),
         products=products,sealed=int(np.ceil(time.time()))))


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("mode",choices=(*CASES,"capture","seal"))
    for name in ("salt","heat","base","archive","out"):
        p.add_argument(name,type=Path)
    a=p.parse_args()
    if a.mode=="capture":
        capture(a.base,a.archive)
    elif a.mode=="seal":
        seal(a.base,a.archive,a.out)
    else:
        estimate(a.salt,a.heat,a.base,a.archive,a.out,a.mode)
