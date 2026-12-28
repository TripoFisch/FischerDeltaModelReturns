"""Compare only the native future hours where the archived forecast and USGS match."""
import json
import math
from pathlib import Path
from datetime import datetime,timezone

import numpy as np
from fdmr_adapters import cnrfc
from fdmr_plugins.river_routing import wave
from fdmr_runner import forecast
from fdmr_store import Store
from extract import HERE,CFG,START,END,SITES,digest

HOUR=3600
DT=900
DAY=24*HOUR
ZIP=HERE.parents[2]/"python/tests/fixtures/cnrfc_2026112418_UpperSacramento.zip"
INPUT=HERE/"sacriver.json"
NAMES=("measured","cnrfc","joined","hold")
BANDS={"1-6":(1,6),"7-24":(7,24),"25-48":(25,48),"49-72":(49,72),"73-120":(73,120),
       "121-168":(121,168),"169+":(169,336),"day1":(1,24),"all":(1,336)}


def inputs():
    obs=json.loads(INPUT.read_bytes())
    assert obs["sites"]==SITES and obs["issue"]==START and obs["stop"]==END
    for p in (CFG,HERE/"extract.py"):
        assert obs["sha256"][p.name]==digest(p)
    issue,series=cnrfc.parse(ZIP.read_bytes(),list(SITES))
    assert issue=="2026112418" and cnrfc.issue_time(issue)==START
    return obs["observations"],series


def handoff(site,point,fc,rows):
    # Match publish.py at input gauges without selecting a downstream routed cell.
    store=Store()
    store.put_values("cnrfc",point,"discharge","m3/s",fc)
    t0=START-7*DAY
    i=(START-t0)//DT
    n=(END-t0)//DT+1
    spec=dict(source="cnrfc",group="UpperSacramento",point=point)
    supplied,_=forecast.river_forecast(store,spec,site,t0,DT,n,START,END,False)
    if supplied is None:
        return None
    def run(records):
        readings=[(t,v) for t,v,_ in records if t<=START]
        measured=wave.regular(readings,t0,DT,i+1)
        joined,stop=forecast.extend(measured,supplied,i,n,DAY//DT)
        return joined,stop
    joined,stop=run(rows)
    assert (joined,stop)==run([(t,v if t<=START else v+1e6,f) for t,v,f in rows])
    first=next((k for k in range(i,n) if supplied[k] is not None),None)
    if first is None or stop is None:
        return None
    return supplied[i:],joined[i:],first-i,stop-i


def pairs(site,point,fc,rows):
    if not rows or not fc:
        return [],dict(reason="missing observations or provider",readings=len(rows),native=len(fc))
    assert all(v.qualifier=="2026112418" for v in fc)
    assert len(set(v.t for v in fc))==len(fc) and len(set(t for t,*_ in rows))==len(rows)
    before=[r for r in rows if r[0]<=START]
    if not before:
        return [],dict(reason="no prior reading")
    then,held,receipt=before[-1]
    who={v.t:v.value for v in fc}
    measured={r[0]:r[1] for r in rows}
    info=dict(age=START-then,held=held,received=receipt,received_by_issue=bool(receipt and receipt<=START),
              native_ahead=sum(START<t<=END for t in who),last_native=max(who),
              complete_issue_clock=START in who and then==START)
    if START-then>HOUR:
        return [],dict(info,reason="stale hold")
    result=handoff(site,point,fc,rows)
    if result is None:
        return [],dict(info,reason="no archived forcing support")
    forcing,flow,f,l=result
    anchor=forcing[f]
    info.update(anchor_s=f*DT,last_s=l*DT,offset=held-anchor,anchor=anchor)
    records=[]
    for t in sorted(set(who).intersection(measured)):
        if not START<t<=END:
            continue
        assert (t-START)%HOUR==0
        lead=(t-START)//HOUR
        k=(t-START)//DT
        assert math.isclose(forcing[k],who[t],abs_tol=1.e-9)
        check=max(0.,who[t]+(held-anchor)*max(1.-lead/24.,0.))
        assert math.isclose(check,flow[k],abs_tol=1.e-8)
        records.append([lead,measured[t],who[t],flow[k],held])
    info["matched"]=len(records)
    info["native_gaps"]=[h for h in range(1,1+(min(max(who),END)-START)//HOUR)
                          if START+h*HOUR not in who]
    info["key_hours"]={str(h):[forcing[h*4],flow[h*4]] for h in (1,6,12,24,48)}
    if info["complete_issue_clock"]:
        info["zero"]=[0,held,who[START],held,held]
    # Sum only contiguous observed hourly intervals. Never score a held provider tail as supplied.
    common={r[0]:r[1:] for r in records}
    if "zero" in info:
        common[0]=info["zero"][1:]
    starts=[t for t in common if t+1 in common]
    if starts:
        volume=np.sum([(np.array(common[t])+common[t+1])*1800 for t in starts],axis=0)
        info["integrated"]=dict(hours=len(starts),m3=dict(zip(NAMES,volume.tolist())),
                                change_m3=float(volume[2]-volume[1]))
    return records,info


def scores(rows,minimum):
    if not rows:return dict(n=0,qualified=False)
    sample=np.asarray(rows)
    result=dict(n=len(rows),qualified=len(rows)>=minimum)
    for j,k in enumerate(NAMES,1):
        y=sample[:,j]
        error=y-sample[:,1]
        peak=int(np.argmax(y))
        result[k]=dict(mae=float(np.abs(error).mean()),rms=float(np.mean(error**2)**.5),
                       bias=float(error.mean()),peak=float(y[peak]),hour=int(sample[peak,0]),
                       edge=peak in [0,len(y)-1],tied=int((y==y.max()).sum())>1)
    return result


def evaluate():
    obs,series=inputs()
    out={}
    for point,site in SITES.items():
        rows,info=pairs(site,point,series.get(point,[]),obs[site])
        bands={k:scores([r for r in rows if lo<=r[0]<=hi],4 if hi-lo<12 else 12)
               for k,(lo,hi) in BANDS.items()}
        days={}
        for i in range(0,(END-START)//HOUR,24):
            width=min((END-START)//HOUR-i,24)
            extent=max(0,min(width,(info.get("last_native",START)-START)//HOUR-i))
            days[str(i//24+1)]=dict(scores([r for r in rows if i<r[0]<=i+width],12),
                                      window_h=width,native_span_h=extent,partial=extent<24)
        out[point]=dict(pairing=info,bands=bands,days=days,rows=rows)
    sources=[Path(__file__),INPUT,ZIP,CFG,HERE/"extract.py",Path(cnrfc.__file__),
             Path(wave.__file__),Path(forecast.__file__)]
    return dict(issue=START,end=END,series=out,columns=["lead_hours",*NAMES],
                sha256={p.name:digest(p) for p in sources})


if __name__=="__main__":
    print(json.dumps(evaluate(),indent=2,allow_nan=False))
