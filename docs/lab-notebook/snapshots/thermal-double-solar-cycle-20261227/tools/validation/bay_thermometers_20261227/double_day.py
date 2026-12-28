"""Test a 12-hour companion to the daily term against the original matched cohorts."""
import json
from pathlib import Path
import numpy as np
import duration
from duration import habitat,phase,recovered,sweep
from history import digest

HERE=Path(__file__).resolve().parent


def projection(h,x,at):
    assert h[-1]<=0 and min(at)>0
    def waves(v):
        return habitat.waves(v,[24.,12.])
    w=np.column_stack((np.ones(len(h)),h/168.,waves(h)))
    coef,_,rank,_=np.linalg.lstsq(w,x,rcond=None)
    assert rank==6
    return x[-1]+(waves(at)-waves(h[-1:]))@coef[2:]


def evaluate():
    sets,cases=recovered.inputs()
    raw=HERE/"recovered.json"
    prior=HERE/"duration.json"
    obs=json.loads(raw.read_bytes())["time"]
    baseline=json.loads(prior.read_bytes())
    methods=(*habitat.NAMES,"solar","double")
    out={}
    for section,feeds in sets.items():
        test=[]
        for label,(_,series,_) in cases.items():
            for r in obs[section]["cases"][label]["rows"]:
                a=series[r["site"]]
                h=(a[:,0]-r["issue"])/3600
                past=(h>-168)&(h<=0)
                future=(h>0)&(h<=24)
                args=(h[past],a[past,1],h[future])
                assert int(future.sum())==r["n"]
                measured=a[future,1]
                one=habitat.score(duration.daily(*args),measured)
                two=habitat.score(projection(*args),measured)
                test.append(dict(r,event=label,solar=one,double=two))
        scores=duration.groups(test,[f["site"] for f in feeds],methods)
        for key in methods[:-1]:
            assert all(abs(scores["all"][key][n]-v)<1.e-7 for n,v in baseline[section]["lunar"]["all"][key].items())
        out[section]=scores
    paths=[Path(__file__),prior,raw,Path(duration.__file__),Path(habitat.__file__)]
    out["sha256"]={p.name:digest(p) for p in paths}
    return out


if __name__=="__main__":print(json.dumps(evaluate(),indent=2,allow_nan=False))
