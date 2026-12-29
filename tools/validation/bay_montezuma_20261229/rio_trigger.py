"""Reconstruct the 2026 temperature provision with strict pre-issue histories."""
from collections import Counter
from datetime import datetime,timedelta
import json

import numpy as np
from fdmr_adapters.cdec import to_utc
from marsh import HERE, MC, CASES, PST, PACIFIC, clock, log_states, save, utc, sha

SOURCES=("RVB-25-E","RVB-25-H","RIV-25-H","RVB-25-D","RVB-146-D")
DATES=CASES[:2]
METHODS=("last","trend","front")
CLOCKS={"PST":PST,"Pacific":PACIFIC}
DAY=86400


def series(key,receipts):
    code,sensor,freq=key.split("-")
    step=dict(E=900,H=3600,D=86400)[freq]
    data=json.loads((MC/(key+".json")).read_bytes())
    counts=Counter(to_utc(v["date"]) for v in data)
    reasons=Counter()
    x={}
    for v in data:
        assert v["stationId"]==code and v["SENSOR_NUM"]==int(sensor) and v["durCode"]==freq
        assert v["units"]==("DEG F" if sensor=="25" else "DEG C")
        t=to_utc(v["date"])
        if counts[t]!=1:reasons["duplicate"]+=1
        elif v["date"]!=v["obsDate"]:reasons["stamp"]+=1
        elif (v["dataFlag"] or "").strip():reasons["flag"]+=1
        elif (t-8*3600)%step:reasons["grid"]+=1
        elif v["value"] is None:reasons["missing"]+=1
        else:
            a=float(v["value"])
            value=(a-32)*5/9 if sensor=="25" else a
            if not 0<=value<=35:reasons["range"]+=1
            else:x[t]=value
    return x,step,dict(supported=len(x),rows=len(data),reasons=dict(reasons),step_s=step)


def start(m,d,z):
    return int(datetime(2026,m,d,tzinfo=z).timestamp())


def averages(x,step,z,rolling):
    first=start(8,6,z) if z==PACIFIC else start(8,5,z)
    # A record stamped exactly at a daily boundary belongs to the next day.
    last=start(9,17,z)
    t=np.arange(first,last,step)
    q=np.array([x.get(i,np.nan) for i in t])
    k=DAY//step
    stride=1 if rolling else k
    w=np.lib.stride_tricks.sliding_window_view(q,k)[::stride]
    good=np.isfinite(w)
    ok=(good.sum(axis=1)>=.9*k)&good.reshape(len(w),4,-1).any(axis=2).all(axis=1)
    v=np.divide(np.nansum(w,axis=1),good.sum(axis=1),out=np.full(len(w),np.nan),where=ok)
    ends=t[k-1::stride]+step
    assert len(ends)==len(v)
    return dict(zip(ends,v,strict=True))


def three(series,t):
    return np.mean([series.get(t-i*DAY,np.nan) for i in range(3)])


def crosses(series,zone):
    result={}
    log=stamp(zone)
    for b in (0.,-.2,.2):
        steps=[]
        bad=[]
        for t in sorted(series):
            if t<start(8,30,CLOCKS[zone]): continue
            m=three(series,t)
            if not np.isfinite(m):
                bad.append(t)
                continue
            if m+b<20.:
                steps.append((t,m+b))
                break
        info=dict(missing_before=len(bad))
        if steps:
            t,m=steps[0]
            info.update(utc=utc(t),time=t,temperature_c=m,lead_to_log_h=(log-t)/3600)
        result[str(b)]=info
    return result


def stamp(zone):
    rows=json.loads((HERE/"dwr.json").read_bytes())["rows"]
    return next(x[zone] for x in rows if x["recorded"].startswith("2026-09-08"))


def run_forecast(c,daily,z):
    issue,end=clock(c)
    zone=CLOCKS[z]
    last=max(t for t in daily if t<=issue)
    v=np.array([daily.get(last-i*DAY,np.nan) for i in range(6,-1,-1)])
    assert np.isfinite(v).all()
    slope=np.polyfit(np.arange(7),v,1)[0]
    delta=(v[-3:].mean()-v[-6:-3].mean())/3
    summary={}
    for model in METHODS:
        fields={k:y for k,y in daily.items() if k<=last}
        for j,t in enumerate(range(last+DAY,end+1,DAY),1):
            change={"last":0.,"trend":slope*sum(.5**(i/3) for i in range(j)),
                    "front":delta*min(j,3)}[model]
            fields[t]=v[-1]+change
        obs=np.array([daily[t] for t in fields if issue<t])
        pred=np.array([fields[t] for t in fields if issue<t])
        valid=np.isfinite(obs)
        summary[model]=dict(crossing=crosses(fields,z),supported=int(valid.sum()),
                            error_c=np.sqrt(np.mean((pred[valid]-obs[valid])**2)))
    return dict(last_day_end=utc(last),slope=slope,front=delta,history=v.tolist(),runs=summary)


def gate_scores(zone,observed=None,forecasts=None):
    source=json.loads((HERE/"audit.json").read_bytes())
    totals={}
    detail={}
    for c in CASES:
        issue,end=clock(c)
        t=np.arange(issue+300,end+1,300)
        mode,count=log_states(t,zone)
        inputs=source["cases"][c]["controls"]
        records=inputs["settings"]
        transitions=np.array([int(datetime.fromisoformat(r[0]).timestamp()) for r in records])
        ix=np.searchsorted(transitions,t,side="right")-1
        assert ix.min()>=0
        given=np.array([r[1+inputs["keys"].index("mscs_op")] for r in records])[ix]
        states={"archive":given,"issue":np.full(len(t),log_states(np.array([issue]),zone)[0][0])}
        if c in DATES:
            assert states["issue"][0]==-10
            events={"calendar":start(8,30,CLOCKS[zone])}
            for method in METHODS:
                events[method]=forecasts[c]["runs"][method]["crossing"]["0.0"].get("time")
            for key,record in observed.items():
                events[key]=record["0.0"].get("time")
            for k,start_time in events.items():
                states[k]=np.where(t>=(start_time or end+1),1.,-10.)
        disagree={k:int((v!=mode).sum()) for k,v in states.items()}
        assert disagree["archive"]==source["cases"][c][zone]["modes_different_steps"]
        if c in DATES:
            for k,n in disagree.items():totals[k]=totals.get(k,0)+n
        detail[c]=dict(steps=len(t),disagreement=disagree,outage=(count!=3).sum())
    return dict(summer=totals,dates=detail)


def diagnose(x,series):
    # CDEC daily labels may denote the preceding or following day.
    def matched(lag):
        a=[v-series[t+lag] for t,v in x.items() if np.isfinite(series.get(t+lag,np.nan))]
        return dict(n=len(a),mean_abs_c=np.abs(a).mean(),max_abs_c=np.abs(a).max())
    return dict(preceding=matched(0),following=matched(DAY))


def main():
    receipts=json.loads((MC/"temperature-sources.json").read_bytes())
    for k,v in receipts.items():assert sha(MC/k)==v["sha256"]
    series_full={k:series(k,receipts) for k in SOURCES}
    result=dict(receipts=receipts,instruments={k:r[-1] for k,r in series_full.items()},cards={
                "RVB":[38.159737,-121.686355],"RIV":[38.159203,-121.684543]},clocks={})
    for z,zone in CLOCKS.items():
        out=result["clocks"][z]={}
        for key,(x,step,summary) in series_full.items():
            if step==DAY:continue
            daily=averages(x,step,zone,False)
            rolling=averages(x,step,zone,True)
            observed=dict(daily=crosses(daily,z),rolling=crosses(rolling,z))
            forecasts={c:run_forecast(c,daily,z) for c in DATES}
            counts=gate_scores(z,observed,forecasts)
            detail=out[key]=dict(daily_c={utc(t):v if np.isfinite(v) else None for t,v in daily.items()},
                                 observed=observed,forecasts=forecasts,gate=counts,log=utc(stamp(z)))
            if z=="PST" and key=="RVB-25-E":
                detail["agency_daily"]={d:diagnose(series_full[d][0],daily) for d in SOURCES[-2:]}
            print(z,key,{k:q["0.0"] for k,q in observed.items()},counts["summer"])
    save("temperature-result.json",result)


if __name__=="__main__":
    main()
