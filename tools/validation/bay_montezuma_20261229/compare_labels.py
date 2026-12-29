"""Identify the timestamp convention of each source independently of solver error."""
from contextlib import closing
import csv
from collections import Counter
from datetime import datetime, timedelta, timezone
import json
import sqlite3

import numpy as np
from fdmr_adapters.cdec import to_utc
from gate_clock import fit, lag, port
from marsh import CASES, MC, HERE, PST, clock, package, save, sha

SENSORS={"CSE":(1,100),"MSL":(1,100),"NSL":(1,20,100),"CLL":(100,)}
SHIFTS=(-60,0,60)


def raw(c,site,k,fmt,receipts):
    if fmt=="json" or k==100:
        path=MC/(c+"-"+site+"-E."+fmt)
        if site=="CLL" and (MC/(c+"-"+site+"-H."+fmt)).exists():
            path=MC/(c+"-"+site+"-H."+fmt)
    else:
        stamp=datetime.fromtimestamp(clock(c)[0],PST)
        path=MC/(stamp.strftime("%m%d")+"-"+site+".csv")
    if not path.exists():
        return {}
    receipts[path.name]=sha(path)
    if fmt=="json":
        data=json.loads(path.read_bytes())
        rows=[(to_utc(r["date"]),r["value"],r["dataFlag"]) for r in data
              if r["SENSOR_NUM"]==k and r["date"]==r["obsDate"]]
    else:
        with path.open() as f:
            rows=[(int(datetime.strptime(r["DATE TIME"],"%Y%m%d %H%M").replace(tzinfo=PST).timestamp()),
                r["VALUE"],r["DATA_FLAG"]) for r in csv.DictReader(f) if int(r["SENSOR_NUMBER"])==k and
                r["DATE TIME"]==r["OBS DATE"]]
    freq=Counter(r[0] for r in rows)
    result={}
    start,end=clock(c)
    for t,v,flag in rows:
        if not start<t<=end or freq[t]>1 or (flag or "").strip():
            continue
        try:
            x=float(v)
        except (TypeError,ValueError):
            continue
        if not np.isfinite(x) or x in (-9997,-9998,-9999):
            continue
        result[t]=x
    return result


def database(c,site):
    path=package(c)/"gauges.sqlite"
    q="""select t,value,qualifier from obs join series on id=series_id
      where source='cdec' and site=? and parameter='specific_conductance'
      and t>? and t<=? order by t"""
    with closing(sqlite3.connect(path.as_uri()+"?mode=ro&immutable=1",uri=True)) as db:
        values = db.execute(q,(site,*clock(c))).fetchall()
    return {t:v for t,v,f in values if v is not None and not (f or "").strip()}


def compare(left,right):
    t=np.array(sorted(t for t in left if all(t+m*60 in right for m in SHIFTS)),dtype=np.int64)
    if not len(t):
        return dict(n=0)
    a=np.array([left[i] for i in t])
    results={}
    for m in SHIFTS:
        b=np.array([right[i+m*60] for i in t])
        results[str(m)]=dict(exact=np.mean(a==b),median_abs=np.median(abs(a-b)),mean_abs=np.mean(abs(a-b)))
    best,next_best,_=sorted(results,key=lambda k:results[k]["exact"],reverse=True)
    ok=len(t)>=400 and results[best]["exact"]>=.95 and results[best]["exact"]-results[next_best]["exact"]>=.10
    return dict(n=len(t),match_minutes=int(best) if ok else None,offset=results)


def noaa(c):
    records={}
    if c not in ("aug19","nov02"):
        return records
    for zone in ("lst","lst_ldt"):
        file=MC/(c+"-port-"+zone+".json")
        raw=json.loads(file.read_bytes())
        gmt=json.loads((MC/(c+"-port.json")).read_bytes())["data"]
        offset=7 if zone=="lst_ldt" and c=="aug19" else 8
        fmt="%Y-%m-%d %H:%M"
        values={r["t"]:r["v"] for r in gmt}
        n=0
        for row in raw["data"]:
            key=(datetime.strptime(row["t"],fmt)+timedelta(hours=offset)).strftime(fmt)
            n+=int(row["v"]==values.get(key))
        records[zone]=dict(sha256=sha(file), expected_hours=offset,n=len(raw["data"]),identical=n)
    return records


def series(t,values):
    return np.array([values.get(i,np.nan) for i in t])


def main():
    audit={}
    for c in CASES:
        z,d=port(c)
        t=np.array(sorted(z))
        row=audit[c]=dict(gmt_utc=noaa(c),gmt_hash=d,receipts={},streams={})
        ec={}
        for site,sensors in SENSORS.items():
            for k in sensors:
                x=raw(c,site,k,"json",row["receipts"])
                v=raw(c,site,k,"csv",row["receipts"])
                r=row["streams"][site+str(k)]=dict(json_n=len(x),csv_n=len(v),json_to_csv=compare(x,v),
                                                  json_phase=lag(t,series(t,z),series(t,x)))
                if k==100:
                    ec[site]=x
                    db=database(c,site)
                    r.update(sqlite_n=len(db),json_to_sqlite=compare(x,db))
        row["collocated"] = dict(offset=compare(ec["CSE"],ec["CLL"]),
                                  phase=lag(t,series(t,ec["CSE"]),series(t,ec["CLL"])))
        print(c,row["gmt_utc"].get("lst_ldt",{}).get("identical"),"comparison minutes, phase")
        for s,v in row["streams"].items():
            print(s,v["json_to_csv"].get("match_minutes"),v.get("json_to_sqlite",{}).get("match_minutes"),
                  round(v["json_phase"].get("minutes",0),2),v["json_to_csv"]["n"])
    urls=json.loads((MC/"dual-urls.json").read_bytes())
    save("clock-source-pairs.json",dict(cases=audit,requests=urls))


if __name__=="__main__":
    main()
