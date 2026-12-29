"""Compare gauge timing with NOAA in GMT before looking at model phase."""
import json
from datetime import datetime, timezone
import sys
import numpy as np
from marsh import MC, HERE, CASES, PST, PACIFIC, clock, sha, save

PERIODS=np.array([12.4206012,12.,23.93447,25.81934])
OMEGA=2*np.pi/PERIODS


def fit(t,z):
    h=(t-t[0])/3600
    m=np.column_stack([np.ones(len(h)),h/np.ptp(h),np.cos(np.outer(h,OMEGA)),np.sin(np.outer(h,OMEGA))])
    b,_,rank,_=np.linalg.lstsq(m,z,rcond=None)
    assert rank==10
    return dict(phase=np.arctan2(b[6],b[2]),amplitude_ft=np.hypot(b[2],b[6]),
                residual_ft=np.sqrt(np.mean((z-m@b)**2)))


def lag(t, ref, x):
    ok = np.isfinite(ref+x)
    n=ok.sum()
    if n<400:
        return {"n":n}
    a,b=(fit(t[ok],v[ok]) for v in (ref,x))
    dp=b["phase"]-a["phase"]
    return dict(n=n,minutes=np.angle(np.exp(1j*dp))*60/OMEGA[0],reference=a,measured=b)


def port(c):
    p=MC/(c+"-port.json")
    j=json.loads(p.read_bytes())
    assert j["metadata"]["id"]=="9415144"
    start,end=clock(c)
    values={}
    for r in j["data"]:
        date=datetime.strptime(r["t"],"%Y-%m-%d %H:%M").replace(tzinfo=timezone.utc)
        t=int(date.timestamp())
        assert start<=t<=end
        if t%1800 or t==start or r["q"]!="v" or r["f"]!="0,0,0,0" or not r["v"].strip():
            continue
        assert t not in values
        values[t]=float(r["v"])
    return values, sha(p)


def stations():
    data={}
    for c in CASES:
        z,digest=port(c)
        with np.load(MC/(c+"-cdec.npz")) as a:
            t=a["t"][1:]
            converted=np.array([datetime.fromtimestamp(i,PST).replace(tzinfo=PACIFIC).timestamp() for i in t])
            row=data[c]=dict(port_sha256=digest)
            for site in ("CSE","MSL","NSL"):
                y=a[site+"1"][1:]
                both = np.isfinite(y) & (t%1800==0)
                k=np.array([z.get(i,np.nan) for i in t])
                j=np.array([z.get(i,np.nan) for i in converted])
                both &= np.isfinite(k+j)
                row[site]={"PST":lag(t[both],k[both],y[both]),
                           "Pacific":lag(converted[both],j[both],y[both])}
    summary={}
    for site in ("CSE","MSL","NSL"):
        d=summary[site]={}
        for zone in ("PST","Pacific"):
            if any("minutes" not in data[c][site][zone] for c in CASES):
                d[zone]={"support":"insufficient"}
                continue
            mins=np.array([data[c][site][zone]["minutes"] for c in CASES])
            d[zone]={"delay_minutes":mins.tolist(),"season_shift_minutes":np.median(mins[:4])-np.median(mins[4:])}
    save("tide-gauges.json",dict(records=data,contrast=summary))
    print(summary)


def simulated():
    _observed=json.loads((HERE/"tide-gauges.json").read_bytes())
    data={}
    for c in CASES:
        p=MC/c/(c+"-base-monitor.npz")
        assert sha(p)==json.loads((HERE/(c+"-base-trace.json")).read_bytes())["monitor_sha256"]
        with np.load(p) as x, np.load(MC/(c+"-cdec.npz")) as a:
            s=x["stages"][5::6]
            t=a["t"][2::2]
            np.testing.assert_equal(s[:,0],t)
            row=data[c]={}
            for name,site,j in (("river_side","MSL",1),("marsh_side","MSL",2),("national_steel","NSL",3)):
                row[name]=lag(t,a[site+"1"][2::2],s[:,j])
    save("tide-reference.json",data)
    for c,x in data.items():
        print(c,{k:round(y["minutes"],1) for k,y in x.items()})


if __name__=="__main__":
    if sys.argv[1]=="gauges":
        stations()
    elif sys.argv[1]=="model":
        simulated()
    else:
        raise ValueError(sys.argv[1])
