"""Resolve two spring-neap envelopes using only pre-issue hourly observations."""
from pathlib import Path
import hashlib
import json
import numpy as np
import hours

H, DAY = hours.H, hours.DAY
PERIODS = [12.4206,12.,23.9345,25.8193]
METHODS = (*hours.METHODS,"resolved")
N = 28*24


def design(h):
    phases = 2*np.pi*h[:,None]/np.array(PERIODS)
    return np.column_stack((np.cos(phases),np.sin(phases)))


def resolved(history, leads):
    assert len(history)==N and np.isfinite(history).all()
    h = np.arange(1-N,1)
    matrix = np.column_stack((np.ones(N),h/N,design(h)))
    coef,_,rank,_ = np.linalg.lstsq(matrix,history,rcond=None)
    assert rank==len(PERIODS)*2+2
    return np.maximum(0.,history[-25:].mean()+design(leads)@coef[2:])


def evaluate():
    obs,sha = hours.archive()
    start = ((min(obs)+DAY-1)//DAY+28)*DAY
    stop = max(obs)-14*DAY
    sample = np.arange(1-N,1)
    trial = np.arange(1,337)
    weights = np.arange(1.,9.)*100.
    artificial = 15000+design(sample)@weights+sample*.6
    expected = artificial[-25:].mean()+design(trial)@weights
    err = float(np.max(abs(resolved(artificial,trial)-expected)))
    assert err<1.e-7 and np.min(resolved(np.zeros(N),trial))==0.
    allrows,by,missing = [],{},[]
    for t in range(start,stop+1,DAY):
        old = hours.history(obs,t,max_gap=6)
        raw = np.array([obs.get(int(r),np.nan) for r in t+H*sample])
        ok = np.flatnonzero(np.isfinite(raw))
        if (not old or len(ok)<.9*N or ok[-1]!=N-1 or np.diff(ok).max()>6
                or ok[0]>6 or np.isnan(raw[-168:]).all()):
            missing.append(hours.stamp(t))
            continue
        clean = np.interp(np.arange(N),ok,raw[ok])
        assert np.array_equal(clean[-25:],old[0][-25:])
        fut = np.array([s for s in range(t+H,t+14*DAY+1,H) if s in obs])
        prediction = hours.predict(t,old[0],fut)
        prediction["resolved"] = resolved(clean,(fut-t)//H)
        new = [dict(t=int(when),origin=t,lead=int((when-t)//H),obs=obs[when],
                    **{m:float(data[i]) for m,data in prediction.items()}) for i,when in enumerate(fut)]
        allrows.extend(new)
        by[hours.stamp(t)] = hours.bands(new,methods=METHODS)
    middle = (start+stop)//2
    return dict(input_sha256=sha, periods=PERIODS, synthetic_peak_error=err,
                sources={f.name:hashlib.sha256(f.read_bytes()).hexdigest() for f in
                        (Path(hours.__file__),Path(hours.sea.__file__),Path(__file__))},
                scores=hours.bands(allrows,methods=METHODS),
                earlier=hours.bands([r for r in allrows if r["origin"]<=middle],methods=METHODS),
                later=hours.bands([r for r in allrows if r["origin"]>middle],methods=METHODS),
                days=hours.bands(allrows,{str(j+1):(24*j+1,24*(j+1)+1) for j in range(14)},METHODS),
                missing=missing,issues=by,
                losses=sum(d["full"]["resolved"]["rms"]>d["full"]["harmonic"]["rms"] for d in by.values()))


if __name__=="__main__":
    print(json.dumps(evaluate(),allow_nan=False,indent=2))
