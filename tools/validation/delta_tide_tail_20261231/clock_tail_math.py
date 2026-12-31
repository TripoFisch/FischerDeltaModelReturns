"""Replay the exact loaded Delta grid, then preserve explicit known tide support."""
from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
import sys

import numpy as np

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/"delta_tide_endpoint_20261231"))
from clock_edge_files import STEP, sf
from tide_transfer import WEEK
from forward import delta

FIELDS=dict(source="cdec",site="MRZ",parameter="gage_height",
            forecast=dict(source=delta.noaa_tides.SOURCE,station="9415102"))


@dataclass(frozen=True)
class Value:
    t:int
    value:float


class Station:
    def __init__(self,observation,tide,issue):
        self.earlier=observation
        self.astronomy=tide
        self.issue=issue
        self.calls=[]

    def values(self,source,site,parameter,start,end,present=False):
        if source==FIELDS["source"]:
            sf.require(end<=self.issue+1 and site=="MRZ" and parameter=="gage_height","cutoff")
            records=self.earlier
        else:
            sf.require(source==delta.noaa_tides.SOURCE and site=="9415102" and parameter==delta.TIDE,"source")
            records=self.astronomy
        self.calls.append((source,start,end))
        return [Value(k,v) for k,v in sorted(records.items()) if start<=k<end and
                (not present or v is not None)]


def supported_shift(pred,raw,t0,step,shift,*,maximum=1):
    """Retain only the minimum number of extra consecutive finite ticks.

    If a requested neighbor is absent, invalid, duplicated or out of reach,
    fall back to the exact old shifted array. Never synthesize the last tick.
    """
    n=len(pred)
    needed=int(np.ceil(max(0.,-shift)))
    if not needed or needed>maximum or not pred or pred[-1] is None:
        return delta.shifted(pred,shift)
    extras={}
    for r in raw:
        if t0+n*step<=r.t<t0+(n+needed)*step:
            if r.t in extras or r.value is None or not np.isfinite(r.value):
                return delta.shifted(pred,shift)
            extras[r.t]=float(r.value)
    wanted=[t0+(n+j)*step for j in range(needed)]
    if not all(t in extras for t in wanted):
        return delta.shifted(pred,shift)
    return delta.shifted(pred+[extras[t] for t in wanted],shift)[:n]


def trial(earlier,astronomy,t,m):
    t0=t-WEEK*STEP
    n=WEEK+1+m
    source=Station(earlier,astronomy,t)
    baseline,_=delta.carried_on(source,FIELDS,t0,n,t,False)
    sf.require(len(source.calls)==2 and source.calls[-1][2]==t0+(n+1)*STEP,"production request count")
    station=Station(earlier,astronomy,t)
    measured=delta.grid(station,FIELDS,t0,n,cutoff=t)
    sf.require(measured[WEEK] is not None,"missing cutoff")
    pv=station.values(delta.noaa_tides.SOURCE,"9415102",delta.TIDE,t0-86400,t0+(n+1)*STEP)
    sf.require(station.calls==source.calls,"changed primary request")
    pred=delta.on_grid([(v.t,v.value) for v in pv],t0,STEP,n)
    k,g,b=delta.fit_tide(measured[:WEEK+1],pred[:WEEK+1],STEP)
    broad=Station(earlier,astronomy,t)
    extra=broad.values(delta.noaa_tides.SOURCE,"9415102",delta.TIDE,t0-86400,t0+(n+8)*STEP)
    waves=dict(control=delta.shifted(pred,k),one=supported_shift(pred,pv,t0,STEP,k),
               enough=supported_shift(pred,extra,t0,STEP,k,maximum=8),
               missing=supported_shift(pred,[v for v in pv if v.t<t0+n*STEP],t0,STEP,k))
    values={}
    for key,wave in waves.items():
        pressure_free=[None if v is None else g*v+b for v in wave]
        extended,_=delta.extend(measured,pressure_free,WEEK,n,delta.BLEND)
        values[key]=np.asarray(extended[WEEK+1:],float)
    np.testing.assert_array_equal(values["control"],baseline[WEEK+1:])
    np.testing.assert_array_equal(values["missing"],values["control"])
    tail=int(np.ceil(max(0.,-k)))
    for name in ("one","enough"):
        np.testing.assert_array_equal(values[name][:m-tail],values["control"][:m-tail])
    return values,dict(lag_min=k*STEP/60,needed=tail,forecast_calls=1,
                       current_grid=len(pred),extra_points=sum(v.t>=t0+n*STEP for v in pv))


def checks():
    pred=[1.,2.,4.,8.,16.,32.]
    cases=[]
    for shift in (-2.,-1.7,-1.,-.15,0.,.15,1.5):
        original=delta.shifted(pred,shift)
        raw=[Value(6,64.),Value(7,128.)]
        for budget in (1,8):
            answer=supported_shift(pred,raw,0,1,shift,maximum=budget)
            expected=original if -shift>budget or shift>=0 else delta.shifted(pred+[64.,128.],shift)[:len(pred)]
            sf.require(answer==expected,"valid neighbors")
            for invalid in ([],[Value(6,None)],[Value(6,np.nan)],[raw[0],raw[0]],raw[1:]):
                sf.require(supported_shift(pred,invalid,0,1,shift,maximum=budget)==original,"fallback")
            cases.append((shift,budget))
    return dict(cases=len(cases),fallback=len(cases)*5)
