"""Use only already-known upstream changes after the last supplied forecast hour."""
from pathlib import Path
import sys
import json
import numpy as np

from transfer import signals, incoming, rolling, HERE, H, sha
sys.path.insert(0,str(HERE.parent/"bay_sacramento_20261227"))
import comparison as c

BANDS=((16,24),(25,48),(49,72),(73,120),(121,168),(169,206),(16,206))
END=15


def evaluate():
    x,shapes,archives=signals.read()
    records=archives["november"]
    issue=c.START
    assert signals.ORIGINS["november"][-1]==issue and c.END==issue+206*H
    t=issue+np.arange(0,206*H+c.DT,c.DT)
    anchor=END*H//c.DT
    all_waves=signals.forecast(records,issue,x,shapes,np.arange(1,207))
    received,series=c.inputs()
    raw=json.loads((c.HERE/"comparison.json").read_bytes())
    assert raw["issue"]==issue and list(c.SITES.values())==list(signals.MAIN[1:])
    joined={}
    output={}
    for i,(point,site) in enumerate(c.SITES.items()):
        up=signals.MAIN[i]
        r=raw["series"][point]
        supplied,flow,first,last=c.handoff(site,point,series[point],received[site])
        assert first==0 and last==anchor and all(v is None for v in supplied[last+1:])
        joined[site]=control=np.array(flow)
        obs=signals.observe(records[site],t)
        native=np.array(r["rows"])
        assert np.array_equal(native[:,0],np.arange(1,16))
        assert np.array_equal(native[:,1],obs[4:anchor+1:4])
        assert np.array_equal(native[:,3],control[4:anchor+1:4])
        assert np.all(control[anchor:]==control[anchor]) and control[0]==obs[0]
        lag=all_waves[site]["nearest"]*H
        predicted=control.copy()
        src=records[up]
        src=src[src[:,0]<=issue]
        assert src[-1,0]==issue
        if up in joined:
            # Only an upstream prediction actually known in this issue, never later measurements.
            src=np.vstack([src,np.c_[t[1:anchor+1],joined[up][1:anchor+1]]])
            predicted[anchor:]=incoming.incoming_wave(*src.T,[t[anchor]],[control[anchor]],
                        t[anchor:],cutoff_s=t[anchor],lag_s=lag,max_gap_s=H)
        else:
            # Keswick's future is unknown. Its last signal may already have passed.
            change=signals.change(src,issue,t[anchor:]-issue,lag)
            predicted[anchor:]+=change-change[0]
        assert np.array_equal(predicted[:anchor+1],control[:anchor+1])
        assert np.all(np.isfinite(predicted)) and np.min(predicted)>=0
        hours=np.arange(1,207)
        y=obs[4::4]
        checks=dict(held=np.full(len(y),obs[0]),fallback=control[4::4],wave=predicted[4::4])
        scores={"1-15":rolling.summarize(dict(joined=native[:,3],held=native[:,4],cnrfc=native[:,2]),
                                           native[:,1],np.ones(END,dtype=bool),np.full(END,issue))}
        for lo,hi in BANDS:
            scores[f"{lo}-{hi}"]=rolling.summarize(checks,y,(hours>=lo)&(hours<=hi),np.full(len(y),issue))
        delta=predicted-control
        output[site]=dict(upstream=up,lag_hours=lag/H,issue_flow=float(obs[0]),
             end_flow=float(control[anchor]),changed_end=float(predicted[-1]),
             maximum_delta=float(abs(delta).max()),change_m3=float((delta[1:]+delta[:-1]).sum()*c.DT/2),
             bands=scores)
    files=[Path(__file__),Path(c.__file__),Path(incoming.__file__),Path(signals.__file__),Path(rolling.__file__),
           c.INPUT,c.ZIP,c.HERE/"comparison.json",signals.HERE/"arrivals.json"]
    return dict(issue=issue,sites=output,inputs={f.name:sha(f) for f in files})
