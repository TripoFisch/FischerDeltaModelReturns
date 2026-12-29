"""Observation fragility of a comparison. No sample is used to alter a forecast."""
from pathlib import Path
import json
import numpy as np


def contrast(y0,y1,a):
    gain=(y0-a)**2-(y1-a)**2
    score=gain.sum()
    # If the reading changes by e the sum of squared errors changes by
    # -2 sum(e*(y0-y1)). Use no field precision claims in this calculation.
    relative=2*(y0-y1)*a
    independent=abs(relative).sum()
    systematic=abs(relative.sum())
    loss=max(abs(relative))
    z=np.sign(score)
    return dict(n=len(a),score=score,independent=independent,systematic=systematic,
                single=loss,without_one=abs(score)-max(z*gain),
                typical=float(np.median(abs(y0-a))-np.median(abs(y1-a))))


def report(c,law,observed,prior,trial,codes,t,launch):
    table={}
    for band,mask in (("whole",t>launch),("d1-2",(t>launch)&(t<=launch+48*3600))):
        rows=table[band]={}
        for j,code in enumerate(codes):
            ok=np.isfinite(observed[:,j])&mask
            if ok.sum()>=24:
                rows[code]=contrast(prior[ok,j],trial[ok,j],observed[ok,j])
    Path(c+"-fragility-"+law+".json").write_text(
        json.dumps(table,allow_nan=False,default=lambda x:x.item(),separators=(",",":"))+"\n")
