"""Compile gate-on-gate checks and station-location comparisons."""
import sys
import numpy as np
import gate_scores as gs
from gate_sensors import ACTIVE, ARMS
from marsh import MC, CASES, HERE, clock, save


def summarize_sides():
    sides = {}
    for c in CASES:
        sides[c] = {a:gs.measures(c,a)["sides"] for a in ("base","physical","physicalpac")}
    save("side-metrics.json", sides)
    summary={}
    for a in ("base","physical","physicalpac"):
        by = summary[a] = {}
        for dates, keys in (("all",CASES),("tidal",("aug19","nov02")),("open",("oct03",))):
            records=by[dates]={}
            for side in ("original","other"):
                f = records[side] = {}
                for band in ("whole","closed"):
                    d=[sides[c][a][band] for c in keys]
                    for metric in ("demeaned","increments"):
                        supported = [r[side+"_stage"][metric] for r in d if metric in r[side+"_stage"]]
                        if supported:
                            f[band+"_"+metric+"_ft"] = np.mean([m["rmse"] for m in supported])
                    ec = [r[side+"_ec"] for r in d if "rmse" in r[side+"_ec"]]
                    if ec:
                        f[band+"_ec"] = np.mean([m["rmse"] for m in ec])
    save("side-summary.json",summary)
    print("Two-sided comparisons", summary)


def count(q):
    s = np.sign(q)
    s = s[s != 0]
    return int((np.diff(s) != 0).sum())


def sensors():
    for c in CASES:
        if c not in ACTIVE:
            # Prove no trigger can fire when the rule input calls only for open gates.
            t = np.arange(*clock(c),300)+300
            m,n = gs.log_states(t[:1],"PST")
            assert m[0]==1 and n[0]==3
            for a in ARMS:
                gs.ALIASES[c][a]=gs.actual(c,"hold")
    gs.report(["issuegate",*ARMS],"sensors")
    changed={}
    for a in ARMS:
        comp=changed[a]={}
        for c in ACTIVE:
            control=gs.actual(c,"hold")
            pair = {}
            with np.load(MC/c/(c+"-"+control+"-monitor.npz")) as b:
                tb=b["stages"]
            for name in (control,a):
                with np.load(MC/c/(c+"-"+name+"-monitor.npz")) as trial:
                    now=trial["stages"]
                    f=gs.measures(c,name)["nsl_q"]
                    pair[name]=dict(open_steps=(now[:,7]>0).sum(), altered_steps=(now[:,7]!=tb[:,7]).sum(),
                                    reversals=count(now[:,4]), nsl_reversals=count(now[:,6]), flow=f)
            comp[c]=pair
        def metric(names, field):
            return np.array([abs(comp[c][n]["flow"][field]) for c,n in zip(ACTIVE,names,strict=True)])
        ctrl = [gs.actual(c,"hold") for c in ACTIVE]
        passed = {}
        for key in ("bias","rmse"):
            b,r=metric(ctrl,key),metric([a]*len(ACTIVE),key)
            passed[key]=dict(reference=b.mean(), candidate=r.mean(), improved=(r<b-1e-8).sum())
        comp["summary"]=passed
    save("sensor-change.json",changed)
    print({a:v["summary"] for a,v in changed.items()})


if __name__ == "__main__":
    gs.ALIASES.update(gs.identity())
    if sys.argv[1]=="sides":
        summarize_sides()
    elif sys.argv[1]=="sensors":
        sensors()
    elif sys.argv[1]=="planned":
        for c in CASES:
            if c!="aug19":
                gs.ALIASES[c]["planned"]=gs.actual(c,"hold")
                gs.ALIASES[c]["plannedpac"]=gs.actual(c,"hold")
        gs.report(["issuegate","planned","plannedpac"],"planned")
    else:
        raise ValueError(sys.argv[1])
