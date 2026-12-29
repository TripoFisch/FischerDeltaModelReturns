"""Compare fixed-pressure experiments. Missing dates are never counted as ties."""
import json
import sys
from unittest.mock import patch

import numpy as np
from gate_clock import lag
import gate_scores as gs
from marsh import MC, HERE, CASES, clock, save, sha
from path_score import load
from tidal_scores import BANDS
from recheck import verified_load

PILOT=("oct03","aug19","nov02")
ARMS=("sections","bend","rim","north")


def measured(c,a,inputs):
    t,obs,reference,_=inputs
    f=MC/c/(c+"-"+a+"-monitor.npz")
    receipt=json.loads((HERE/(c+"-"+a+"-trace.json")).read_bytes())
    assert sha(f)==receipt["monitor_sha256"]
    with np.load(f) as src,np.load(MC/(c+"-checked.npz")) as flow:
        y=src["stages"][2::3]
        np.testing.assert_array_equal(t,y[:,0])
        np.testing.assert_array_equal(t,flow["t"][1:])
        actual=flow["NSL20"][1:]*gs.CFS
    series=dict(river_side=y[:,1],marsh_side=y[:,2],NSL=y[:,3],
                CSE=reference["own"]["CSE"] if a=="base" else y[:,9])
    out={}
    for key,p in series.items():
        x=obs[key]
        ok=np.isfinite(x+p)
        assert ok.sum()>=400
        err=p[ok]-x[ok]
        r=out[key]=dict(n=ok.sum(),raw_level_rmse_ft=np.sqrt(np.mean(err**2)),
                        demeaned_rmse_ft=err.std(),mae_ft=np.abs(err).mean())
        if key!="CSE":
            both=ok&np.isfinite(obs["CSE"])
            measured=lag(t[both],obs["CSE"][both],x[both])["minutes"]
            model=lag(t[both],series["CSE"][both],p[both])["minutes"]
            r.update(n_joint=both.sum(),relative_observed=measured,
                     relative_model=model,phase_error_min=model-measured)
            head=(p-series["CSE"]-x+obs["CSE"])[both]
            r["head_demeaned_rmse_ft"]=head.std()
            r["head_rmse_ft"]=np.sqrt(np.mean(head**2))
    out["delay_metric"]=np.mean([abs(out[k]["phase_error_min"]) for k in ("marsh_side","NSL")])
    out["nsl_flow"]=gs.stats(y[:,6]*gs.CFS,actual,t>0)
    with np.load(gs.PRIOR/(c+"-observed.npz")) as z, gs.get(c,a) as model:
        np.testing.assert_array_equal(t,model["t"])
        np.testing.assert_array_equal(t,z["t"])
        h=(t-clock(c)[0])/3600
        concentration={}
        target,pred=z["actual"],model["y"]
        names=z["names"].tolist()
        for band,(lo,hi) in BANDS.items():
            r=concentration[band]={}
            for j,name in enumerate(names):
                keep=(h>lo)&(h<=hi)&np.isfinite(target[:,j])
                if keep.sum()>=24:
                    r[name]=gs.stats(pred[:,j],target[:,j],keep)
        out["concentration"]=concentration
        local=[r["rmse"] for k,r in concentration["whole"].items() if k in gs.CORE]
        assert local
        out["core_ec"]=np.mean(local)
        out["all_ec"]=np.mean([r["rmse"] for r in concentration["whole"].values()])
    q=json.loads((MC/(c+"-"+a+".json")).read_bytes())
    out.update(remainder=q["residual"],minimum=q["minimum"],continuity=q["water_continuity"],record=receipt)
    assert out["remainder"]<1e-6 and out["minimum"]>=0
    return out


def digest(data,a):
    pilot=[c for c in PILOT if a in data[c]]
    d=dict(dates=pilot)
    if not pilot:
        return d
    joint=np.ones(len(pilot),dtype=bool)
    for field in ("delay_metric","nsl_flow","core_ec","all_ec"):
        def value(c,m):
            v=data[c][m][field]
            return v["rmse"] if field=="nsl_flow" else v
        b=np.array([value(c,"base") for c in pilot])
        r=np.array([value(c,a) for c in pilot])
        d[field]=dict(reference=b.mean(),candidate=r.mean(),improved=(r<b).sum())
        if field in ("delay_metric","nsl_flow"):
            joint &= r<b
    d["both_improved"]=joint.sum()
    d["pass_screen"]=len(pilot)==3 and d["both_improved"]>=2 and all(d[k]["candidate"]<d[k]["reference"] and d[k]["improved"]>=2
                                        for k in ("delay_metric","nsl_flow"))
    return d


def run(save_name=None):
    data={}
    for c in CASES:
        inputs=load(c)
        rows=data[c]={}
        for a in ("base",*ARMS):
            if not (HERE/(c+"-"+a+"-trace.json")).is_file():
                continue
            rows[a]=r=measured(c,a,inputs)
            print(c,a,*[round(float(x),3) for x in (r["delay_metric"],r["nsl_flow"]["rmse"],r["core_ec"],r["all_ec"])])
    summary={a:digest(data,a) for a in ARMS}
    full=[a for a in ARMS if summary[a].get("pass_screen") and all(a in data[c] for c in CASES)]
    if save_name:
        save(save_name+"-summary.json",summary)
        save(save_name+"-detail.json",data)
        if full:
            with patch.object(np,"load",verified_load):
                gs.report(full,"marsh-delay")
    print("screen",{a:s.get("pass_screen") for a,s in summary.items()})


def admit(a):
    """Record the paired pressure and flow decision before extending an arm."""
    assert a in ARMS
    d={c:{k:measured(c,k,q) for k in ("base",a)} for c in PILOT for q in [load(c)]}
    result=digest(d,a)
    save(a+"-admission.json",result)
    print(a,result)
    return result["pass_screen"]


if __name__=="__main__":
    if len(sys.argv)>1 and sys.argv[1]=="admit":
        raise SystemExit(0 if admit(sys.argv[2]) else 12)
    run(sys.argv[1] if len(sys.argv)>1 else None)
