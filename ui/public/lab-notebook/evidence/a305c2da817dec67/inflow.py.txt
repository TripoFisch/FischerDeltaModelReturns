"""Paired archive shifts with consistent input histories, transport and clocks."""
import hashlib
import json
from pathlib import Path
import sys

import numpy as np
import four
import carry
import paired
import seasons

HERE = Path(__file__).resolve().parent
PREV = seasons.PRIOR


def hours_score(t,q,model,obs,keep):
    valid = np.flatnonzero(keep)
    return seasons.by_flow(model[valid],obs[valid],q[valid])


def phase(t,q,obs,model,lo,hi):
    selected = (t>lo)&(t<=hi)
    keep = selected & np.isfinite(obs)
    report = hours_score(t,q,model,obs,keep)
    if not keep.any():
        return report
    report["n_missing"] = int(np.count_nonzero(selected&(t%3600==0)&~keep))
    qi = np.maximum(0,q)
    report["incoming_coverage"] = float(qi[keep].sum()/qi[selected&(t%3600==0)].sum())
    report["model_volume_weighted"] = float(np.average(model[selected],weights=qi[selected]))
    report["model_time_mean"] = float(model[selected].mean())
    at_hours = np.flatnonzero(selected&(t%3600==0))
    # Use only hourly pairs that remain observed over the entire lag scan.
    x = obs[at_hours]
    k = np.arange(3,len(x)-3)
    idx = k[np.isfinite(x[k])]
    if len(idx)>=24:
        a = q[at_hours]
        corr = {str(j):float(np.corrcoef(x[idx],a[idx+j])[0,1]) for j in range(-3,4)}
        report["flow_shift_h_correlation"] = corr
        # Nearest peak inflow time relative to a well-supported local conductivity maximum.
        peaks = [i for i in idx if np.isfinite(x[i-1:i+2]).all() and x[i]>x[i-1] and x[i]>=x[i+1]]
        report["maxima"] = len(peaks)
        report["peaks_on_flood"] = sum(int(a[i]>0) for i in peaks)
    return report


def evaluate():
    control = paired.read(paired.STORM)
    origin = control["origin"]
    hold = {k:v["hold"] for k,v in paired.read(carry.PREV/"gauges.json")["stations"].items()}
    receipts = [Path(__file__),Path(carry.__file__),Path(paired.__file__),Path(seasons.__file__),
                paired.STORM,carry.PREV/"gauges.json",PREV/"harmonic.json",PREV/"harmonic.npz",four.MRZ]
    with np.load(PREV/"harmonic.npz",allow_pickle=False) as f:
        water = dict(f)
    t = water["t"]
    before = t<=origin
    q = water["qin"].astype(float)-water["qout"].astype(float)
    obs = np.full(len(t),np.nan)
    with np.load(four.MRZ,allow_pickle=False) as f:
        readings=f["mrz"]
    assert np.array_equal(t[np.searchsorted(t,readings[:,0])],readings[:,0])
    obs[np.searchsorted(t,readings[:,0])] = readings[:,1]
    methods = {"original":water["old"],"two":water["new"]}
    out = {}
    checks = {}
    archive,digest = four.hours.archive()
    old = water["old"]
    prior = None
    two = paired.read(PREV/"harmonic.json")
    for label in four.MODES:
        record, raw = HERE/(label+".json"),HERE/(label+".npz")
        receipts.extend([record,raw])
        test = paired.read(record)
        for file in (Path(four.__file__),raw,Path(four.spring.__file__),Path(four.hours.__file__),
                     Path(four.boundary.__file__),Path(four.engine.__file__),paired.STORM,four.MRZ):
            assert carry.digest(file)==test["sha256"][file.name]
        for k in ("origin","end","analysis","held_out","own_water_sha256"):
            assert test[k]==control[k]
        for key in ("initial_state_sha256","branch_state_sha256","analysis_observation_cutoff"):
            assert test["pairing"][key]==control["pairing"][key]
        assert test["pairing"]["identical_before_analysis"]
        with np.load(raw,allow_pickle=False) as f:
            trace=dict(f)
        if prior is None:
            prior=trace["prior"]
        assert np.array_equal(prior,trace["prior"])
        for k in ("t","old","qin","qout"):
            assert np.array_equal(water[k],trace[k])
        methods[label]=new=trace["new"]
        assert np.array_equal(old[before],new[before])
        candidate=four.forecast(t[before],old[before],t[~before],label)
        if label=="mrz-fixed":
            candidate=four.constrained(candidate,old[~before],trace["qin"][~before])
        assert np.allclose(candidate,new[~before],rtol=0,atol=1.e-7)
        coast=carry.boundary(origin,trace)
        data=paired.common(control["rows"],test["rows"],hold,origin,same_flow=False)
        prior_two=paired.common(control["rows"],two["rows"],hold,origin,same_flow=False)
        assert len(data)==len(prior_two)==58
        for r,b in zip(data,prior_two,strict=True):
            assert (r["gauge"],r["lead_day"],r["measured"])==(b["gauge"],b["lead_day"],b["measured"])
            r["two"]=b["candidate"]
        summary=paired.summary(data,["free","assimilated","two","candidate","changed_free","hold"],control["held_out"])
        groups={**summary["sites"],**summary["leads"]}
        changes={k:v["candidate"]["mae"]/v["assimilated"]["mae"]-1 for k,v in groups.items() if v["n"]}
        budgets=paired.balance(test)
        assert all(abs(s)<1.e-6 for s in budgets.values())
        changes_in={k:test[k+"_mass_check"]["in"]-control[k+"_mass_check"]["in"] for k in ("free","analysis")}
        # Require the independent input integral and solver counters to agree within the ledger tolerance.
        assert all(abs(delta-coast["change"])<1.e-8*coast["old"]["in_ec_volume"] for delta in changes_in.values())
        charges=[]
        flood=trace["qin"][~before].astype(float)
        diff=(new-old)[~before]
        for i in range(0,len(flood),298):
            charges.append(float(300*flood[i:i+298]@diff[i:i+298]))
        if label=="mrz-fixed":
            assert max(map(abs,charges))<1.
        summary.update(coast=coast,budgets=budgets,counter_changes=changes_in,
                       lunar_day_change=charges,regressions={k:v for k,v in changes.items() if v>.05})
        out[label]=summary
    # Compare the later historical archive with both original pre-issue series.
    pre_times = [int(k) for k in t[before] if k%3600==0 and int(k) in archive and k>origin-7*86400]
    known = {int(k):float(v) for k,v in prior if k<=origin}
    assert len(known)==len(prior)
    available = [k for k in known if k in archive]
    joint = [k for k in pre_times if k in known]
    obs[np.searchsorted(t,pre_times)] = [archive[k] for k in pre_times]
    def compare(keys,source):
        if not keys:
            return dict(n=0)
        e = np.array([source(k)-archive[k] for k in keys])
        return dict(n=len(keys),changed=int(np.count_nonzero(e)),mae=float(abs(e).mean()),maximum=float(abs(e).max()))
    checks.update(archive=digest,store_n=len(prior),stored=compare(available,known.get),
                  joint=compare(joint,known.get),dss=compare(pre_times,lambda k:old[np.searchsorted(t,k)]),
                  fit_hours=sum(k in archive for k in range(origin-671*3600,origin+1,3600)))
    intervals={"full":(origin,t[-1]),"first":(origin,origin+72*3600),"week2":(origin+7*86400,t[-1])}
    phases={label:{k:phase(t,q,obs,x,lo,hi) for k,(lo,hi) in intervals.items()} for label,x in methods.items()}
    phases["history"]=phase(t,q,obs,old,origin-7*86400,origin)
    return dict(cases=out,history=checks,phases=phases,sha256=paired.hashes(receipts))


if __name__=="__main__":
    print(json.dumps(evaluate(),allow_nan=False,indent=2))
