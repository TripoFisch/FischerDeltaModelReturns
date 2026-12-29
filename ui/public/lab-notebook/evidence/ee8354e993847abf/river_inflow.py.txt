"""Station-for-station check of instantaneous forcing in HYDRO tidefiles."""
from collections import Counter
import sqlite3

import h5py
import numpy as np
from fdmr_plugins.dsm2.fields import interval_s, tidefile_start
from fdmr_runner import delta
from warm import driver
from marsh import package, clock, CASES, save
from path_score import observed

SPEC={
    "sac":("usgs","11447650"),
    "vernalis":("usgs","11303500"),
    "yolo":("usgs","11453000"),
    "cosumnes":("usgs","11335000"),
    "yolo_toe":("cdec","LIS"),
}


def compare(input_values,obs):
    pairs=np.isfinite(input_values+obs)
    s=dict(n=pairs.sum(),possible=len(obs))
    if s["n"]>=400:
        y,z=input_values[pairs],obs[pairs]
        s.update(applied=y.mean(),measured=z.mean(),bias=(y-z).mean(),rmse=np.sqrt(np.mean((y-z)**2)),
                 mae=np.abs(y-z).mean(),max_abs=np.abs(y-z).max())
        if min(y.std(),z.std())>1e-7:
            s["pearson"]=np.corrcoef(y,z)[0,1]
    return s


def centered(x):
    y=np.full(len(x),np.nan)
    # Same later central sample as production, but require all 100 source values.
    y[50:len(y)-49]=np.convolve(x,np.ones(100)/100,mode="valid")
    return y


def series(db,t,source,site,kind="discharge"):
    rows=db.execute("""SELECT t, value, qualifier, unit, fetched_at FROM obs JOIN series
                    ON series.id = obs.series_id WHERE source=? AND site=? AND parameter=?
                    AND t>=? AND t<=? AND value IS NOT NULL ORDER BY t""",
                    (source,site,kind,int(t[0]),int(t[-1]))).fetchall()
    valid={"Approved","Provisional"} if source=="usgs" else {"",None}
    assert all(r[3]==("m3/s" if kind=="discharge" else "m") for r in rows)
    data={r[0]:r[1] for r in rows if r[2] in valid}
    return np.array([data.get(ts,np.nan) for ts in t]),dict(
        source=source,site=site,flags=dict(Counter(str(r[2]) for r in rows)),n=len(rows),
        fetched_after_issue=sum(r[4]>(t[0]-900) for r in rows))


def measure(c):
    start,end=clock(c)
    model=package(c)
    tf=driver.output.tidefile(model/("20261119T1200Z-asof" if c=="nov19" else "run"))
    cfg=delta.load(model/"region")
    live={(r["source"],r["site"]):r for r in cfg["live"] if r["parameter"]=="discharge"}
    t,y,_=observed(c)
    assert t[0]==start+900 and t[-1]==end
    d={}
    with h5py.File(tf,"r") as h,sqlite3.connect((model/"gauges.sqlite").as_uri()+"?mode=ro&immutable=1",uri=True) as db:
        names=[s["name"].decode().strip() for s in h["hydro/geometry/qext"][:]]
        data=h["hydro/data/inst qext flow"]
        times=h["hydro/data/channel flow"]
        dt=int(interval_s(times.attrs["interval"][0]))
        t0=tidefile_start(times.attrs["start_time"][0])
        idx=(t-t0)//dt
        assert idx[0]>=0 and idx[-1]<len(data) and dt==300 and len(data)==len(times)
        np.testing.assert_array_equal(t,t0+idx*dt)
        for name,pair in SPEC.items():
            k=names.index(name)
            raw=data[idx[0]:idx[-1]+1:3,k].astype(float)*.3048**3
            assert names.count(name)==1
            x,meta=series(db,t,*pair)
            m=d[name]=dict(meta=meta,path=live[pair]["path"],center_hours=live[pair].get("average_h",0))
            assert m["center_hours"]==(25 if name=="sac" else 0)
            for label,mask in (("whole",t>start),("week1",t<=start+7*86400),("week2",t>start+7*86400)):
                seg=m[label]={"instant":compare(raw[mask],x[mask]),
                              "both_25h":compare(centered(raw)[mask],centered(x)[mask])}
                if name=="sac":
                    seg["instant_vs_25h"]=compare(raw[mask],centered(x)[mask])
        mrz,meta=series(db,t,"cdec","MRZ","gage_height")
        d["western_level_m"]=dict(meta=meta,fresh_against_archived=compare(y["MRZ"]*.3048,mrz))
    return d


if __name__=="__main__":
    out={}
    for c in CASES:
        d=out[c]=measure(c)
        print(c,{k:(r["whole"]["instant"]["n"],r["whole"]["instant"].get("rmse")) for k,r in d.items() if "whole" in r})
    save("river-inflow.json",out)
