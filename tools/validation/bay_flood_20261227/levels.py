"""Compare the shared sea stage with measured heights and exchange on both waters."""
import hashlib
import json
from pathlib import Path
import numpy as np
from seasons import PRIOR, HERE

HEIGHT = HERE/"mrz-field.npz"
SALINITY = HERE.parent/"bay_port_20261227/nov19-profile.npz"
DSS = PRIOR/"harmonic.npz"


def error(t,m,o,ok,step):
    ix = np.flatnonzero(ok)
    if not len(ix):
        return {"n":0}
    e = m[ix]-o[ix]
    h = 10800//step
    inside = ix[(ix>=ix.min()+h)&(ix<=ix.max()-h)]
    out = dict(n=len(ix),bias=float(e.mean()),rms=float((e@e/len(e))**.5),
               centered=float(np.std(e)), observed_range=float(np.ptp(o[ix])),
               modeled_range=float(np.ptp(m[ix])))
    if len(inside)>=24:
        corr = [(k,float(np.corrcoef(m[inside+k],o[inside])[0,1])) for k in range(-h,h+1)]
        lag,best = max(corr,key=lambda r:r[1])
        out.update(best_model_delay_min=lag*step//60,correlation=best,
                   unshifted=dict(corr)[0],lag_pairs=len(inside))
    return out


def scores(t,z,observed,q,ref,x,ix):
    out = dict(flow=error(t,q,ref,ix,300),
               stage=error(t,z,observed,ix&np.isfinite(observed),300))
    point = ix&np.isfinite(x)
    if point.any():
        out["concentration_n"]=int(point.sum())
        out["concentration_vs_stage"]=float(np.corrcoef(x[point],z[point])[0,1])
    if len(np.flatnonzero(point&np.isfinite(observed)))>10:
        common = point&np.isfinite(observed)
        out["concentration_vs_observed_stage"]=float(np.corrcoef(x[common],observed[common])[0,1])
    out["sign_disagreements"]=int(np.count_nonzero((q[ix]>0)!=(ref[ix]>0)))
    for k,b in (("own",q[ix]),("reference",ref[ix])):
        out[k] = dict(reversals=int(np.count_nonzero(np.diff(b>0))),
                      flood_m3=float(np.maximum(0.,b).sum()*300),
                      ebb_m3=float(np.maximum(0.,-b).sum()*300))
    daily = []
    for start in range(int(t[ix][0])-300,int(t[ix][-1])-86400+1,86400):
        valid = (t>start)&(t<=start+86400)&np.isfinite(observed)&ix
        if valid.sum()>=72:
            daily.append([float(a(z[valid])-a(observed[valid])) for a in (np.max,np.min)])
    if daily:
        out["extremes"] = dict(days=len(daily),mean_high_low_error=np.mean(daily,axis=0).tolist())
    return out


def evaluate():
    control = json.loads((HERE.parent/"bay_november_20261227/hydro.json").read_bytes())
    start=control["origin"]
    with np.load(HEIGHT,allow_pickle=False) as f:
        assert str(f["raw_sha256"])==control["sha256"]["hist_fc_mss.h5"]
        assert str(f["source_sha256"])==hashlib.sha256((HERE/"height.py").read_bytes()).hexdigest()
        assert f["outward"].tolist()==[441] and not any(f[k].size for k in ("inward","externals","openings"))
        t,z,ref,g = (f[k] for k in ("t","z","ref","gauge"))
    with np.load(DSS,allow_pickle=False) as f:
        assert np.array_equal(t,f["t"]) and np.all(np.diff(t)==300)
        q = f["qin"].astype(float)-f["qout"]
    obs = np.full(len(t),np.nan)
    idx = np.searchsorted(t,g[:,0])
    assert np.array_equal(t[idx],g[:,0])
    obs[idx] = g[:,1]
    with np.load(SALINITY,allow_pickle=False) as f:
        ec = f["mrz"]
    x = np.full(len(t),np.nan)
    idx = np.searchsorted(t,ec[:,0])
    assert np.array_equal(t[idx],ec[:,0])
    x[idx] = ec[:,1]
    bands = dict(before=(start-7*86400,start),full=(start,t[-1]),first=(start,start+72*3600),
                 second_week=(start+7*86400,t[-1]))
    values = {k:scores(t,z,obs,q,ref,x,(t>lo)&(t<=hi)) for k,(lo,hi) in bands.items()}
    return dict(periods=values, sha256={f.name:hashlib.sha256(f.read_bytes()).hexdigest()
                for f in (HEIGHT,SALINITY,DSS,Path(__file__),HERE/"height.py")})


if __name__=="__main__":
    print(json.dumps(evaluate(),indent=2,allow_nan=False))
