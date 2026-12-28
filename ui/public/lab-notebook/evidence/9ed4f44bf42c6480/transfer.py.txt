"""Test a single Sacramento reach with physically timed, delayed measurements."""
from collections import defaultdict
from datetime import datetime, timezone
import json
from pathlib import Path
import sys

import numpy as np
from fdmr_plugins.river_routing import incoming
from summer import HERE, PAIR, REFERENCE, START, STOP, sha

sys.path.insert(0,str(REFERENCE.parent))
import signals
import rolling

H=3600
UP,DOWN=PAIR
DELAYS=(0,1,3,6)
OLD=REFERENCE.parent/"rolling.json"


def warm():
    file=HERE/"warmflow.npz"
    report=json.loads(file.with_suffix(".json").read_bytes())
    for p in (file,HERE/"summer.py",REFERENCE):
        assert sha(p)==report["sha256"][p.name]
    assert report["sha256"]["gauges.sqlite"]==json.loads(REFERENCE.read_bytes())["inputs"]["gauges.sqlite"]
    assert report["first"]==START and report["last"]==STOP
    with np.load(file,allow_pickle=False) as data:
        series={s:data[s] for s in PAIR}
    for k,v in series.items():
        assert len(v)==report["counts"][k][1]
        assert np.all((v[:,0]>=START)&(v[:,0]<=STOP))
        assert np.all(np.diff(v[:,0])>0) and np.all(np.isfinite(v))
    return series


def predict(records,anchor,targets,geometry):
    x,shapes=geometry
    gauges=[]
    cuts={}
    for key in PAIR:
        values=records[key]
        a,b=np.searchsorted(values[:,0],[anchor-72*H,anchor])
        if b-a<72 or b>=len(values) or values[b,0]!=anchor:
            return None
        cuts[key]=values[a:b+1]
        gauges.append(signals.model.GaugeRecord(x[key],shapes[key],[float(values[a:b,1].mean())]))
    clock=signals.model.wave_clock(x[DOWN],gauges)
    lag=clock(x[DOWN])-clock(x[UP])
    t,q=cuts[UP].T
    u,v=cuts[DOWN].T
    output=incoming.incoming_wave(t,q,u,v,targets,cutoff_s=anchor,lag_s=lag,max_gap_s=H)
    held=np.full(len(output),v[-1])
    reference=held+signals.change(cuts[UP],anchor,targets-anchor,lag)
    assert not (reference<0).any()
    np.testing.assert_allclose(output,reference,atol=1e-6,rtol=0)
    return lag/H,held,output


def score(rows,delays):
    result=dict(starts=len(rows))
    result["missing_by_delay"]={str(d):sum(d not in r[3] for r in rows) for d in delays}
    common=[r for r in rows if all(d in r[3] for d in delays)]
    result["usable_starts"]=len(common)
    if not common:
        return result
    hours=np.concatenate([r[1] for r in common])
    observations=np.concatenate([r[2] for r in common])
    origins=np.concatenate([np.full(len(r[1]),r[0]) for r in common])
    full=np.concatenate([np.full(len(r[1]),r[1][-1]==336) for r in common])
    values={}
    masks={"all":hours>0,"first12":hours<=12}
    for lo,hi in rolling.BANDS:
        masks[f"{lo}-{hi}"]=(hours>=lo)&(hours<=hi)
    spans={}
    for d in delays:
        lag=np.array([r[3][d][0] for r in common])
        spans[str(d)]=dict(low=float(lag.min()),high=float(lag.max()),exhausted_at_issue=int((lag<=d).sum()))
        for i,name in enumerate(("held","wave"),1):
            values[name+str(d)]=np.concatenate([r[3][d][i] for r in common])
        masks["transit"+str(d)]=hours+d<=np.repeat(lag,[len(r[1]) for r in common])
    result["lag"]=spans
    result["bands"]={prefix+name:rolling.summarize(values,observations,selected&mask,origins)
                     for name,mask in masks.items() for prefix,selected in (("",hours>0),("full_",full))}
    return result


def verify_control(report,period):
    prior=json.loads(OLD.read_bytes())["periods"][period][DOWN]
    assert prior["issues"]==report["starts"]==report["usable_starts"]
    np.testing.assert_allclose(prior["nearest"],[report["lag"]["0"][k] for k in ("low","high")],atol=1e-6,rtol=0)
    for name,prev in prior["bands"].items():
        if name in ("after_first","late"):
            continue
        label={"through_first":"transit0","full_origin":"full_all"}.get(name,name)
        row=report["bands"][label]
        assert row["paired"]==prev["paired"]
        for old,new in (("near","wave0"),("held","held0")):
            for metric,value in prev["methods"][old].items():
                assert abs(value-row["methods"][new][metric])<1e-6


def group(rows):
    return dict(now=score(rows,(0,)),latency=score(rows,DELAYS))


def run(period,records,geometry):
    first,last=(START+7*24*H,STOP) if period=="warm" else (signals.START[period]+7*24*H,signals.STOP[period])
    rows=[]
    months=defaultdict(list)
    for t in range(first,last,6*H):
        hours=np.arange(1,1+min(336,(last-t)//H))
        if not len(hours):
            continue
        targets=t+hours*H
        predictions={d:q for d in DELAYS if (q:=predict(records,t-d*H,targets,geometry)) is not None}
        obs=signals.observe(records[DOWN],targets)
        row=t,hours,obs,predictions
        rows.append(row)
        months[datetime.fromtimestamp(t,timezone.utc).strftime("%Y-%m")].append(row)
    aggregate=group(rows)
    if period!="warm":
        verify_control(aggregate["now"],period)
    return dict(all=aggregate,months={k:group(v) for k,v in months.items()})


def evaluate():
    x,shapes,archives=signals.read()
    geometry=(x,shapes)
    studies={p:run(p,records,geometry) for p,records in archives.items()}
    studies["warm"]=run("warm",warm(),geometry)
    files=[HERE/"warmflow.json",OLD,Path(__file__),Path(incoming.__file__),Path(signals.__file__),
           Path(rolling.__file__),Path(signals.model.__file__),Path(signals.model.__file__).parent/"causal.py"]
    return dict(periods=studies,inputs={f.name:sha(f) for f in files})
