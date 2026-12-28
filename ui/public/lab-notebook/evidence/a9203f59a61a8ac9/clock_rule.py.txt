"""Prospective diagnostic of gate evidence on a trailing window, in seconds."""
from pathlib import Path
import hashlib
import json
import numpy as np
from fdmr_plugins.dsm2 import gates

H = 3600
D = 24*H
HERE = Path(__file__).resolve().parent
FILE = HERE/"gatehistory.npz"
PREVIOUS = HERE.parent/"bay_martinez_head_20261227/estuary.npz"


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def sources():
    info = json.loads(FILE.with_suffix(".json").read_bytes())
    for path in (FILE,HERE/"extract.py",PREVIOUS.with_suffix(".json")):
        assert info["hashes"][path.name]==sha(path)
    with np.load(FILE,allow_pickle=False) as records, np.load(PREVIOUS,allow_pickle=False) as old:
        assert sha(PREVIOUS)==json.loads(PREVIOUS.with_suffix(".json").read_bytes())["hashes"][PREVIOUS.name]
        samples = records["discharge"]
        assert np.isfinite(samples).all() and np.all(np.diff(samples[:,0])>0)
        np.testing.assert_array_equal(samples[samples[:,0]>=info["origin"]-6*H],old["DLC_discharge"])
        return info, samples,records["setting"],old["t"],old["DLC_flow"].mean(axis=1)


def history(a,t,receipt):
    # Use an explicit time mask even when the caller supplies more than two days.
    times = a[:,0]
    i,j = np.searchsorted(times,[t-2*D,t],side="right")
    prior = a[i:j]
    if receipt:
        prior=prior[(prior[:,2]>=prior[:,0])&(prior[:,2]<=t)]
    return prior


def estimate(a,t,rule,*,receipt):
    past=history(a,t,receipt)
    if not len(past) or past[0,0]>t-2*D+H or past[-1,0]<t-H:
        return None
    states=gates.states_by_rule(past[:,:2].tolist(),rule)
    standard=bool(states[-1][1])
    window=int(rule["max_gap_h"]*H)
    recent=past[past[:,0]>t-window]
    if not len(recent) or recent[0,0]>t-window+H or np.any(np.diff(recent[:,0])>H):
        return None
    high=past[abs(past[:,1])>=rule["open_above"],0]
    extended=standard
    if len(high)>=2 and high[-1]-high[-2]<=window and t-high[-1]<window:
        # A real sampling gap between the two large observations invalidates
        # the extension, even if it lies just outside the trailing eight hours.
        if np.any(np.diff(past[past[:,0]>=high[-2],0])>H):
            return None
        extended=True
    return standard,extended


def evidence(a,t,rule):
    """Support in (t, t + eight hours]. No use of provider state as truth."""
    n=int(rule["max_gap_h"])
    i,j=np.searchsorted(a[:,0],[t,t+n*H],side="right")
    b=a[i:j]
    if len(b)<n or len(np.unique(np.ceil((b[:,0]-t)/H)))<n or np.any(np.diff(b[:,0])>H):
        return None
    large=int((abs(b[:,1])>=rule["open_above"]).sum())
    return True if large>=2 else (False if not large else None)


def day(a,t,rule):
    blocks = [evidence(a,t+i*8*H,rule) for i in range(3)]
    if any(v is None for v in blocks):
        return None
    return any(blocks)


def errors(rows):
    n=len(rows)
    out=dict(n=n,positive=sum(ref for _,ref in rows))
    for j,method in enumerate(("observed_rule","through_slack")):
        misses=sum(int(ref and not state[j]) for state,ref in rows)
        false=sum(int(not ref and state[j]) for state,ref in rows)
        out[method]=dict(false_open=false,false_shut=misses,wrong=misses+false)
    return out
