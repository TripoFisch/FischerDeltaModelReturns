"""Change forecasts in the Sacramento network using only the history at issue."""
import hashlib
import json
import sys
from pathlib import Path
import tomllib

import numpy as np

from junctions import (ALL, AMERICAN, APR, BEAR, BOUNDS, FEATHER, FREEPORT, HERE,
                       NOV, VERONA, digest)

WILKINS=HERE.parent/"bay_wilkins_20261227"
BUDGET=HERE.parent/"river_budget"
sys.path[:0]=[str(WILKINS),str(BUDGET)]
import transfer
import transit
from fdmr_plugins.river_routing import incoming

signals=transfer.signals
rolling=transfer.rolling
C,W=transfer.PAIR
V,F=VERONA,FREEPORT
L,R,A=FEATHER,BEAR,AMERICAN
DT=900
H=3600
PRIOR=DT*np.arange(-99,1)
PLAN=BUDGET/"transit_plan.toml"
SECTIONS=BUDGET/"inputs/tributary_measurements.json"
BUNDLE=HERE/"junctionflow.npz"


def inputs():
    rec=json.loads(BUNDLE.with_suffix(".json").read_bytes())
    assert rec["periods"]=={k:list(v) for k,v in BOUNDS.items()}
    for p in (BUNDLE,APR,NOV,HERE/"junctions.py"):
        assert digest(p)==rec["study"][p.name]
    old=json.loads(APR.read_bytes())["inputs"]
    old["gauges.sqlite"]=json.loads(NOV.read_bytes())["november"]["sha256"]
    assert all(old[k]==v for k,v in rec["data"].items())
    assert digest(PLAN)==json.loads(APR.read_bytes())["plan"]
    plan=tomllib.loads(PLAN.read_text(encoding="utf8"))
    # The original Windows capture uses CRLF. Confirm its exact digest as well
    # as the parsed equality checked by sections.py on the guest.
    windows=SECTIONS.read_bytes().replace(b"\r\n",b"\n").replace(b"\n",b"\r\n")
    assert hashlib.sha256(windows).hexdigest()==plan["measurements_sha256"]==old[SECTIONS.name]
    stations=json.loads(SECTIONS.read_bytes())["stations"]
    fits={name:transit.fit_area(transit._rows(station,name)) for name,station in stations.items()}
    x,shapes,raw=signals.read()
    primary=json.loads(signals.REFERENCE.read_bytes())
    shapes.update({k:signals.ChannelShape(**primary["channel_shapes"][k]) for k in (V,F)})
    raw["warm"]=transfer.warm()
    with np.load(BUNDLE,allow_pickle=False) as arrays:
        for p,(lo,hi) in BOUNDS.items():
            for k in ALL:
                key=p+"_"+k
                v=arrays[key]
                assert len(v)==rec["counts"][key][1] and np.all(np.diff(v[:,0])>0)
                assert np.isfinite(v).all() and ((lo<=v[:,0])&(v[:,0]<=hi)).all()
                raw[p][k]=v
    return raw,(x,shapes,plan["length_m"],fits)


def history(source,t):
    past={}
    means={}
    for k in (C,W,V,F,L,R,A):
        q=source[k]
        j=np.searchsorted(q[:,0],t)
        i=np.searchsorted(q[:,0],t-72*H)
        if j-i<72 or j==len(q) or q[j,0]!=t:
            continue
        mean=float(q[i:j,1].mean())
        if mean>0:
            means[k]=mean
            past[k]=q[np.searchsorted(q[:,0],t-7*24*H):j+1]
    return past,means


def times(geometry,means):
    x,shapes,length,fit=geometry
    gauges=[signals.model.GaugeRecord(x[k],shapes[k],[means[k]]) for k in (C,W,V,F) if k in means]
    if len(gauges)<2:
        return {},[]
    clock=signals.model.wave_clock(x[F],gauges)
    delays={}
    flags=[]
    for up,down in ((C,W),(W,V),(V,F)):
        if up in means and down in means:
            delays[up]=clock(x[down])-clock(x[up])

    def branch(key,label,q):
        f=fit[key]
        if not f["measured_flow_min_m3s"]<=q<=f["measured_flow_max_m3s"]:
            flags.append(label)
        return length[label]*(f["area_a"]*q**f["area_b"])/(1.5*q)

    if W in delays and L in means and R in means:
        end=clock(x[V])-clock(x["11407000"])
        end+=branch("gridley_historical","feather_bear_to_sacramento",means[L]+means[R])
        delays[L]=end+branch("gridley_historical","feather_fsb_to_bear",means[L])
        delays[R]=end+branch("bear","bear_gauge_to_feather",means[R])
    if V in delays and A in means:
        delays[A]=clock(x[F])-clock(x[A])+branch("american","american_gauge_to_sacramento",means[A])
    assert all(d>0 for d in delays.values())
    return delays,flags


def project(past,k,t,lead,lag):
    """Water change relative to the source that arrives at time t.

    Negative leads describe past arrivals for the preceding tidal average.
    No interpolation endpoint may have a timestamp later than issue.
    """
    source=past[k]
    at=np.minimum(np.r_[0.,lead]-lag,0.)+t
    # Interpolation across two historical records is permitted at issue.
    j=np.searchsorted(source[:,0],at)
    assert j.max()<len(source)
    left=np.maximum(0,j-1)
    ok=(at==source[j,0])|((j>0)&(source[j,0]-source[left,0]<=H))
    assert np.all(source[j,0]<=t)
    v=np.interp(at,*source.T)
    v[~ok]=np.nan
    return v[1:]-v[0]


def verona(past,t,lead,lag):
    """At a junction, add only changes from the source paths entering it."""
    if W not in lag:
        return {}
    base=project(past,W,t,lead,lag[W])
    result={"wilkins":base}
    if L in lag:
        result["feather"]=base+project(past,L,t,lead,lag[L])
        result["all"]=result["feather"]+project(past,R,t,lead,lag[R])
    if C in lag:
        after=lead>lag[W]
        extra=np.zeros_like(lead,dtype=float)
        if after.any():
            translated=incoming.incoming_wave(*past[C].T,*past[W].T,t+lead[after]-lag[W],
                              cutoff_s=t,lag_s=lag[C],max_gap_s=H)
            extra[after]=translated-past[W][-1,1]
        result["colusa"]=base+extra
        if "all" in result:
            result["combined"]=result["all"]+extra
    return result


def freeport(past,t,lead,lag):
    """Predict a block mean by differencing delayed input means."""
    if V not in lag or A not in lag:
        return {}
    local=project(past,V,t,lead,lag[V])
    result={"verona":local,"american":local+project(past,A,t,lead,lag[A])}
    upper=verona(past,t,np.maximum(0.,lead-lag[V]),lag)
    for key in ("all","combined"):
        if key in upper:
            result[key]=result["american"]+np.where(lead>lag[V],upper[key],0.)
    return result


def blocks(q):
    return q.reshape(-1,100).mean(axis=1)


def evaluate_start(source,t,last,geometry):
    past,means=history(source,t)
    lag,flags=times(geometry,means)
    n=min((last-t)//H,336)
    h=np.arange(1,n+1)
    panels={}
    if W in lag:
        v=verona(past,t,h*H,lag)
        held=np.full(len(h),past[V][-1,1])
        q=dict(held=held,**{k:held+a for k,a in v.items()})
        if "colusa" in q:
            ok=h*H<=lag[W]
            np.testing.assert_array_equal(q["colusa"][ok],q["wilkins"][ok])
        panels["verona"]=dict(lead=h,pred=q,obs=signals.observe(source[V],t+h*H))
    if V in lag and A in lag and n>=25:
        measured=signals.observe(past[F],t+PRIOR)
        if np.isfinite(measured).all():
            ahead=np.arange(1,100*(n//25)+1)*DT
            routed=freeport(past,t,np.r_[PRIOR,ahead],lag)
            held=np.full(n//25,float(measured.mean()))
            q=dict(held=held,raw=np.full(len(held),measured[-1]))
            for k,a in routed.items():
                values=blocks(a)
                q[k]=held+(values[1:]-values[0])
            panels["freeport"]=dict(lead=np.arange(1,len(held)+1),pred=q,
                 obs=blocks(signals.observe(source[F],t+ahead)))
    return dict(issue=t,full=n==336,lag=lag,extrapolated=flags,panels=panels)
