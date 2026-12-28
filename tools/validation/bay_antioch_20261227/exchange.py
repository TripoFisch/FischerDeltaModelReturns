"""Test the necessary amplitude and phase relation for one linear storage volume."""
from pathlib import Path
import json
import math

import numpy as np
import transect_scores as scores

P=12.4206


def basis(h):
    phase=2*np.pi*h[:,None]/np.array([P,12.,23.9345,25.8193])
    return np.column_stack([np.ones(len(h)),h/168.,np.cos(phase),np.sin(phase)])


def contrast(h,values):
    x=basis(h)
    fit,_,rank,_=np.linalg.lstsq(x,values,rcond=None)
    result={"rank":int(rank),"condition":float(np.linalg.cond(x))}
    if rank<len(fit):
        return result
    # y = a cos(w t) + b sin(w t). Its positive maximum occurs at phase atan2(b,a).
    phase=np.arctan2(fit[6],fit[2])
    amplitude=np.hypot(fit[2],fit[6])
    result["amplitudes"]=dict(zip(("observed","free","analysis"),amplitude.tolist()))
    for i,name in [(1,"free"),(2,"analysis")]:
        if min(amplitude[0],amplitude[i])<=10.:
            continue
        delta=(phase[0]-phase[i]+np.pi)%(2*np.pi)-np.pi
        ratio=float(amplitude[0]/amplitude[i])
        allowed=bool(0<delta<np.pi/2)
        possible=math.cos(delta) if allowed else None
        result[name]=dict(lag_hours=float(P*delta/(2*np.pi)),ratio=ratio,
                          in_range=allowed,implied_ratio=possible,
                          discrepancy=ratio-possible if allowed else None,
                          consistent=allowed and abs(ratio-possible)<=.2)
    return result


def evaluate():
    events={}
    for case in scores.CASES:
        info,data,rows,receipt=scores.load(case)
        out={}
        for site in scores.SITES:
            days,keep,_=scores.supported(info,data,rows,site)
            n=len(np.unique(days[keep]))
            coverage=float(keep.mean())
            r=out[site]=dict(days=n,coverage=coverage,n=int(keep.sum()))
            if n<10 or coverage<.75:
                continue
            h=(data["t"][keep]-info["origin"])/3600
            r.update(contrast(h,data[site][keep,:3]))
        events[case]=dict(sites=out,receipt=receipt)
    return dict(events=events,sha256={p.name:scores.digest(p) for p in [Path(__file__),Path(scores.__file__)]})


if __name__=="__main__":print(json.dumps(evaluate(),indent=2,allow_nan=False))
