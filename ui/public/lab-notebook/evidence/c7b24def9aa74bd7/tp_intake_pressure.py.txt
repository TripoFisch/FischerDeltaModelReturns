"""A return head is a pressure clue, not a gate log."""
from itertools import groupby
import json
from unittest.mock import patch

import numpy as np

import discovery_check as cover
from marsh import HERE,MC,CASES,clock,save,sha
from tp_hydro_sources import ROOT


def historical(c):
    t=clock(c[3:])[0]
    return t-7*86400,t


def series(c,table):
    x={}
    ledgers={}
    p="pre"+c
    with patch.object(cover,"ROOT",ROOT),patch.object(cover,"clock",historical):
        for site in ("TPS","TPI"):
            for fmt in ("json","csv"):
                table[p+"-"+site+"."+fmt]["utc"]=historical(p)
            t,a,d=cover.read(site,p,"json",table)
            s,b,q=cover.read(site,p,"csv",table)
            np.testing.assert_array_equal(t,s)
            good=np.isfinite(a+b)
            assert t[-1]==clock(c)[0] and len(t)==672
            peak=np.max(abs(a[good]-b[good])) if good.any() else None
            ok=good&(abs(a-b)<1.e-4)
            y=np.where(ok,a,np.nan)
            i=0
            excluded=[]
            counts=[(v,sum(1 for k in sequence)) for v,sequence in groupby(y)]
            for v,k in counts:
                if k>=48 and np.isfinite(v):
                    excluded.append([int(t[i]),k])
                    y[i:i+k]=np.nan
                i+=k
            x[site]=y
            ledgers[site]=dict(json=d,csv=q,difference=peak,withheld=excluded,common=np.isfinite(y).sum())
    return t,x["TPS"],x["TPI"],ledgers


def assess(times,outside,inside,delay=6,hours=72,error=0.):
    last=times[-1]-3600*delay
    select=(times>last-hours*3600)&(times<=last)
    valid=select&np.isfinite(outside+inside)
    coverage=np.mean(valid[select])
    if coverage<.8:return dict(coverage=coverage,passes=False)
    d=inside+error-outside
    consecutive=valid&np.r_[False,valid[:-1]]
    dx=np.diff(outside)[consecutive[1:]]
    dy=np.diff(inside)[consecutive[1:]]
    decline=np.sum((dx<-.0100001)&(dy<-.0100001)&(d[consecutive]>.0200001))
    noise=d[valid]
    pos,neg=(noise>.0200001).sum(),(noise<-.0200001).sum()
    o,i=outside[valid],inside[valid]
    def ranks(v):
        # Resolve floating point artifacts below the 0.01 ft reporting precision.
        _,indices,counts=np.unique(np.round(v,6),return_inverse=True,return_counts=True)
        return (np.cumsum(counts)-.5*(counts-1))[indices]
    corr=np.corrcoef(ranks(dx),ranks(dy))[0,1]
    if not np.isfinite(corr) or min(o.std(),i.std())==0:
        return dict(coverage=coverage,passes=False)
    ratio=i.std()/o.std()
    offset=noise.mean()/o.std()
    flags=dict(swing=min(np.ptp(o),np.ptp(i))>.5,either=min(pos,neg)>=20,
               falling=decline>=20,correlation=corr>.5,ratio=.5<=ratio<=1.5,bias=abs(offset)<=.2)
    return dict(coverage=coverage,n=valid.sum(),inside_high=pos,outside_high=neg,falling=decline,
                range_in=np.ptp(i),range_out=np.ptp(o),std_ratio=ratio,normalized_head=offset,
                head=noise.mean(),rank_change=corr,final=last,checks=flags,passes=bool(all(flags.values())))


def main():
    table=json.loads((HERE/"tp-intake-sources.json").read_bytes())
    output={}
    for c in CASES:
        t,x,y,ref=series(c,table)
        dates={"72":assess(t,x,y),"48":assess(t,x,y,hours=48),"120":assess(t,x,y,hours=120),
            "lag":assess(t,x,y,delay=12),"higher":assess(t,x,y,error=.05),"lower":assess(t,x,y,error=-.05)}
        first=dates["72"]["passes"]
        windows=sum(dates[k]["passes"] for k in ("48","120","lag"))
        stable=dates["higher"]["passes"] and dates["lower"]["passes"]
        output[c]=dict(observations=ref,diagnosis=dates,pressure=first,admitted=bool(first and windows>=2),
                       datum_stable=bool(stable))
        print(c,"admitted",output[c]["admitted"],"stable",stable,[k for k,v in dates.items() if v["passes"]],
               dates["72"].get("checks"))
    save("tp-intake-pressure.json",output)


if __name__=="__main__":main()
