"""Compare hypotheses without reassigning the DBD gauge to another arm."""
import json
import sys
import numpy as np

import discovery_gauges as dg
import gate_scores as gs
from node_recheck import trace
from node197_geometry import normalize
from marsh import HERE,MC,CASES,clock,save,sha

REFERENCES={"base":"nbase","vmin":"vmin","oopen":"oopen","ototal":"ototal"}


def loaded(c,a):
    if a in REFERENCES.values():
        t,inside,outside,_,q1,q2=dg.archive(c,a)
        return t,inside,outside,inside,q1,q2
    d=trace(c,a)
    entry=d["equation"]["law"]
    f=MC/"step/connect"/(c+"-"+a+"-ports.npz")
    assert sha(f)==entry["sha"]
    with np.load(f) as y:
        _,wet,source,_,q1,q2=y["trace"].T
        east=y["east"]
    if d["canal"]["west"]==d["canal"]["east"]:
        np.testing.assert_array_equal(east,wet)
    i,j=clock(c)
    t=np.arange(i+900,j+1,900)
    take=d["issue"]+np.arange(3,len(wet)-d["issue"],3)
    assert len(t)==len(take) and take[-1]==len(wet)-1
    assert d["parameters"]["start"]==i-(d["issue"]-1)*300
    return t,wet[take]/.3048,source[take]/.3048,east[take]/.3048,q1[take],q2[take]


def gauge(c,arms,weights,raw):
    file=dg.ROOT/(c+"-checked.npz")
    assert sha(file)==raw["digest"]
    with np.load(file) as x:
        t=x["t"]
        observed=dict(DBI=x["DBI"],DBD=x["DBD"],DBI_minus_DBD=x["DBI"]-x["DBD"])
    data={a:loaded(c,k) for a,k in arms.items()}
    for y in data.values():np.testing.assert_array_equal(t,y[0])
    comparisons={}
    for support,w in weights.items():
        m={}
        for k,(_,west,outside,east,_,_) in data.items():
            intake=(1-w)*outside+w*east
            m[k]=dict(DBI=intake,DBD=west,DBI_minus_DBD=intake-west)
        comparisons[support]={site:{band:dg.series(t,observed[site],{k:v[site] for k,v in m.items()},band)
                   for band in dg.BANDS} for site in dg.BODY}
    return comparisons


def nearby(c,arms):
    positions=trace(c,"oopen")["opening"]["distances"]
    selected=sorted(positions,key=lambda k:positions[k]["distance"])[:5]
    with np.load(gs.PRIOR/(c+"-observed.npz")) as g:
        t=g["t"]
        h=(t-clock(c)[0])/3600
        names=g["names"].tolist()
        obs=g["actual"]
    raw={}
    for arm,k in arms.items():
        with gs.get(c,k) as x:
            np.testing.assert_array_equal(x["t"],t)
            raw[arm]=x["y"]
    result={}
    for band,(a,b) in gs.ts.BANDS.items():
        legal={}
        for j,name in enumerate(names):
            present=(h>a)&(h<=b)&np.isfinite(obs[:,j])
            if present.sum()>=24:
                legal[name]={key:gs.stats(y[:,j],obs[:,j],present) for key,y in raw.items()}
        row=result[band]=dict(n=len(legal),closest=selected,near={k:legal.get(k) for k in selected})
        for label,items in (("all",list(legal.values())),("local",[legal[k] for k in selected if k in legal])):
            row[label]=gs.summary([dict(r,prior=r["base"]) for r in items],list(arms))
            row[label+"_failures"]={arm:[[k,d[arm]["rmse"]/d["base"]["rmse"]-1] for k,d in legal.items()
                    if (label=="all" or k in selected) and d["base"]["rmse"]>0 and
                    d[arm]["rmse"]>d["base"]["rmse"]*1.05] for arm in arms}
    return result


def reversals(c,arms):
    def properties(a):
        t,west,outside,east,qe,qw=loaded(c,a)
        p=trace(c,a)
        mate=MC/(c+"-"+a+"-operations.npz")
        with np.load(mate) as f,np.load(MC/(c+"-nbase-operations.npz")) as base:
            changed=np.flatnonzero(np.max(abs(f["applied"]-base["applied"]),axis=1)>0)
            first=f["times"][changed[0]]-clock(c)[0] if changed.size else None
        figures=dict(east_west_difference_ft=dict(low=(east-west).min(),high=(east-west).max(),
                 absolute=np.mean(abs(east-west))),withdrawals=dict(changed=changed.size,first_sec=first),
                 claim=p.get("canal",{}).get("eligible"),duration=p["runtime"],
                 parts=len(p["subdivided"]),salt=p["transport"],water=p["continuity"])
        for k,x in (("east",qe),("west",qw)):
            v=x[np.abs(x)>1.e-8]
            figures[k]=dict(negative=np.sum(x< -1.e-8),positive=np.sum(x>1.e-8),
                           reversals=np.sum(v[1:]*v[:-1]<0),mean=x.mean(),maximum=x.max(),minimum=x.min())
        return figures
    return {k:properties(a) for k,a in arms.items()}



def examine(name,dates,extra):
    weights,receipt=dg.locations()
    arms=dict(REFERENCES,**{k:k for k in extra})
    rows={c:gauge(c,arms,weights,receipt["sources"][c]) for c in dates}
    local={c:nearby(c,arms) for c in dates}
    water={c:reversals(c,arms) for c in dates}
    summary=dg.summary(rows)
    review={}
    for a,v in summary.items():
        score=v["exterior"]["whole"]
        local_gain=np.mean([value["whole"]["local"]["base"]["rmse"]-value["whole"]["local"][a]["rmse"]
                          for value in local.values()])
        condition=all(water[c][a]["claim"] for c in dates)
        responsive=any(water[c][a]["withdrawals"]["changed"] for c in dates)
        stage=np.mean([score[k]["gain"] for k in ("DBI","DBD")])
        head=score["DBI_minus_DBD"]["gain"]
        review[a]=dict(geometry_and_physics=bool(condition),gauges=v["all_support"],
             stage=stage,head=head,nearby=local_gain,operation_changed=responsive,
             screening=bool(condition and max(stage,head,local_gain)>0.))
        print(a,round(score["DBI"]["rmse"],5),round(score["DBD"]["rmse"],5),
            round(score["DBI_minus_DBD"]["rmse"],5),v["all_support"],
            round(float(local_gain),6),condition,responsive)
    save(name+"-gauges.json",normalize(dict(method=weights,observations=rows)))
    save(name+"-coverage.json",normalize(dict(salt=local,flow=water)))
    save(name+"-screen.json",normalize(dict(dates=dates,arms=arms,review=review,
           gauges=sha(HERE/(name+"-gauges.json")),coverage=sha(HERE/(name+"-coverage.json")),support=summary)))


if __name__=="__main__":examine(sys.argv[1],sys.argv[2].split(","),sys.argv[3:])
