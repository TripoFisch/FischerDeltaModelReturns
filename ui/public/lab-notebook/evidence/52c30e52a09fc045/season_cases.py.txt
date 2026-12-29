"""Prospective gate-setting mechanism and explicit historical comparisons for 2026."""
from unittest.mock import patch
import json
import sys

import numpy as np
import gate_cases
import gate_scores as gs
from marsh import CASES, RADIAL, HERE, clock, sha, schedule, save
from gate_audit import topology
from recheck import verified_load

POLICY=("summer","stay","seen","reported","shutdown")


def current(c):
    issue,_=clock(c)
    # Only a record dated at or before issue may determine its state.
    data=json.loads((HERE/"dwr.json").read_bytes())["rows"]
    old=[r for r in data if r["PST"]<=issue][-1]
    assert old["gates"] in (["Open"]*3,["Tidal"]*3)
    return 1. if old["gates"][0]=="Open" else -10.


def decide(c,test):
    if c not in CASES[:2]:
        return None
    assert current(c)==-10
    if test=="seen":
        d=json.loads((HERE/"temperature-result.json").read_bytes())
        return d["clocks"]["PST"]["RVB-25-E"]["observed"]["daily"]["0.0"]["time"]
    d=json.loads((HERE/"temperature-cutoff.json").read_bytes())
    assert d["source"]==sha(HERE/"temperature-result.json")
    run=d["replays"]["PST"]["RVB-25-E"][c]
    assert run["events"]["trend"]==run["events"]["front"]
    return run["events"]["last" if test=="stay" else "trend"]


def settings(c,test,ts,ts_in):
    assert test in POLICY
    issue,end=clock(c)
    ix=(ts>issue)&(ts<=end)
    t=ts[ix]
    preset=np.column_stack([ts_in[k][ix] for k in RADIAL])
    choice=np.zeros(len(t),dtype=bool)
    mode=np.full(len(t),current(c))
    if c in CASES[:2]:
        choice[:]=True
        dt=decide(c,test)
        if dt is not None:
            mode[t>=dt]=1.
    elif test=="reported":
        choice[:]=True
    elif test=="shutdown":
        choice=preset[:,0]==0.
    preset[choice,0]=mode[choice]
    preset[choice,1]=.667
    preset[choice,2]=np.where(mode[choice]==1.,.667,0.)
    return ix,preset


def identify():
    aliases={}
    signatures={}
    for c in CASES:
        t=np.arange(*clock(c),300)+300
        _,x=topology(c,t)
        table={}
        known={}
        for a in ("base",*gs.ARMS,*POLICY):
            key="hold" if a=="issuegate" else a
            f=settings if key in POLICY else schedule
            _,values=f(c,key,t,x)
            full=values.tobytes()
            table[a]=known.setdefault(full,key)
            signatures.setdefault(c,{})[a]=dict(assigned=table[a],steps=len(t),
                       mode_count={str(v):int((values[:,0]==v).sum()) for v in np.unique(values[:,0])})
        table["hold"]=table["issuegate"]
        aliases[c]=table
    return aliases,signatures


def preserve():
    aliases,signatures=identify()
    save("season-identities.json",dict(aliases=aliases,signatures=signatures))
    for c in CASES:
        print(c,[a for a in POLICY if aliases[c][a]==a])


def install():
    frozen=json.loads((HERE/"season-identities.json").read_bytes())
    aliases,signatures=identify()
    assert frozen==dict(aliases=aliases,signatures=signatures)
    gs.ALIASES.update(aliases)


def score():
    install()
    with patch.object(np,"load",verified_load):
        gs.report(POLICY,"season")
    report=json.loads((HERE/"season-water.json").read_bytes())
    checks={}
    by_case={}
    for c in CASES[:2]:
        tests=by_case[c]={}
        with np.load(gs.PRIOR/(c+"-observed.npz")) as z:
            obs=z["actual"]
            j=[k for k,n in enumerate(z["names"].tolist()) if n in gs.CORE and np.isfinite(obs[:,k]).sum()>=24]
            assert j
            for a in ("base",*POLICY):
                with gs.get(c,a) as run:
                    np.testing.assert_array_equal(run["t"],z["t"])
                    errors=np.sqrt(np.nanmean((run["y"][:,j]-obs[:,j])**2,axis=0))
                tests[a]=dict(ec=errors.mean(),sites=len(j),flow=report[a][c]["nsl_q"]["rmse"])
    for a in POLICY:
        checks[a]=all(d[a]["ec"]<d["base"]["ec"] and d[a]["flow"]<=d["base"]["flow"] for d in by_case.values())
    save("season-dates.json",dict(by_case=by_case,checks=checks))
    print(by_case)


if __name__=="__main__":
    task=sys.argv[1]
    if task=="identify":
        preserve()
    elif task=="score":
        score()
    else:
        c=task
        frozen=json.loads((HERE/"season-identities.json").read_bytes())
        with patch.object(gate_cases,"schedule",settings):
            for option in sys.argv[2:]:
                assert frozen["aliases"][c][option]==option
                gate_cases.run(c,option)
