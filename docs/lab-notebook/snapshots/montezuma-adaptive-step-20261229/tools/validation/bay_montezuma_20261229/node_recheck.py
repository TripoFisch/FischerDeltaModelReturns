"""Numerical equivalence and generalization checks for the independent inlets."""
import json
import sys
from unittest.mock import patch
import numpy as np

from marsh import HERE,MC,CASES,save,sha,clock
import gate_scores as gs
from recheck import verified_load


def read(name):
    return json.loads((HERE/name).read_bytes())


def trace(c,a):
    name=c+"-"+a
    d=read(name+"-trace.json")
    assert d["valid"] and d["prescribed_equal"]
    assert d["transport"]<1.e-6 and d["continuity"]<1.e-6 and d["minimum"]>=0
    for what,suffix in (("forecast",""),("checks","-checks"),("history","-history"),("operations","-operations")):
        if what in d:assert d[what]==sha(MC/(name+suffix+".npz"))
    return d


def gate_pair(c,a,b,checklaw):
    x,y=trace(c,a),trace(c,b)
    assert y["old"]==x["forecast"] and y["western"]==x["checks"]
    assert y["split"] and not x["split"]
    assert x["last"]==y["last"] and x["issue"]==y["issue"]
    keys=("reach_flow","tp_flow")
    tol=y["differences"]
    critical={k:tol[k]["relative"] for k in keys}
    def archive(arm,tail):
        return np.load(MC/(c+"-"+arm+"-"+tail+".npz"))
    with archive(a,"history") as m,archive(b,"history") as n:
        for k in keys:
            d=np.max(abs(m[k].astype(float)-n[k].astype(float)))
            np.testing.assert_allclose(critical[k],d/max(1e-12,abs(m[k].astype(float)).max()))
        for j,k in enumerate(x["tom"]["neighbors"]):
            left=m["local_flow"][:,j].astype(float)
            diff=abs(left-n["local_flow"][:,j])
            critical[str(k)]=diff.max()/max(abs(left).max(),1.e-12)
    check=dict(ec=y["ec_peak"]<=.1,stage=y["level_peak"]<=.0001,
               flow=max(critical.values())<=.0001,strict_ec=y["strict"])
    if "operations" in x:
        with archive(a,"operations") as m,archive(b,"operations") as n:
            changed=(m["applied"]!=n["applied"]).any(axis=1)
        first=int(np.argmax(changed))+1-x["issue"]
        switches=dict(steps=int(changed.sum()),identical=not changed.any(),
                      first_sec=first*300 if changed.any() else None)
        check.update(withdrawals=switches["identical"])
    else:
        # The earlier adaptive probe retained interval fluxes and
        # local water rather than instantaneous command ledgers.
        switches=dict(applied=None,source_flux=y["vs_standard"]["qext"])
    endpoints=[]
    for v in (x,y):
        r=dict(arm=v["arm"],duration=v["runtime"],steps=v["last"],
               extra=sum(k-1 for _,k in v["subdivided"]),retries=len(v["subdivided"]),
               transport=v["transport"],closure=v["ledger"]["closure_relative"],
               continuity=v["continuity"],readonly=v["prescribed_equal"])
        if "equation" in v:
            eq=v["equation"]
            r.update(slow=eq["slow"],n=eq["iterations"],median=eq["median"],peak=eq["peak"],cpu=eq["cpu"])
            if checklaw:
                law=eq["law"]
                east=law["east"]
                r.update(violations=east["violations"],max_residual=east["worst"],
                    forbidden=east["reverse"],west=law["west"]["violations"],
                    local_pass=bool(not east["violations"] and not east["reverse"] and not law["west"]["violations"]))
        endpoints.append(r)
    if checklaw:check.update(equation=all(v["local_pass"] for v in endpoints))
    physical=all(v for k,v in check.items() if k!="strict_ec")
    return dict(pair=[a,b],records=[sha(HERE/(c+"-"+u+"-trace.json")) for u in (a,b)],
                check=check,passes=bool(physical),status=endpoints,changes=switches,
                largest_stage=y["level_peak"],largest_ec=y["ec_peak"],flow=critical,
                worst_case=max((y["stations"][0],y["west"][0]),key=lambda u:abs(u["peak_difference"])))


def paired(name,cases,modes,law=True):
    d={}
    for c in cases:
        row=d[c]={}
        for a,b in modes:
            t=row[b]=gate_pair(c,a,b,law)
            print(c,b,round(t["largest_ec"],6),round(t["largest_stage"],8),
                  round(max(t["flow"].values()),7),t["changes"].get("steps"),t["check"])
    save(name+"-pairs.json",d)


def network(name,arms):
    for c in CASES:
        for a in arms:trace(c,a)
    with (patch.object(gs.pair,"get",gs.get),patch.object(gs.ts,"get",gs.get),
          patch.object(gs.ts,"TARGET",gs.pair.TARGET),patch.object(gs.old,"save",save),
          patch.object(gs.old,"HERE",HERE),patch.object(np,"load",verified_load)):
        tab,checks,matched=gs.summarize(list(arms),name)
    assert tab["all"]["pairs"]==233 and abs(tab["all"]["prior"]["rmse"]-433.9251806554227)<1e-8
    assert all(matched["whole"][s]["wins"]+matched["whole"][s]["losses"]==21 for s in arms)
    expected=read("oct03-oopen-trace.json")["opening"]["distances"]
    closest=sorted(expected,key=lambda k:expected[k]["distance"])[:5]
    named={}
    for c in CASES:
        labels=read(c+"-oopen-trace.json")["opening"]["distances"]
        assert closest==sorted(labels,key=lambda k:labels[k]["distance"])[:5]
        with np.load(gs.PRIOR/(c+"-observed.npz")) as s:
            coords={k:k for k in closest}
            assert set(coords)==set(closest) and set(coords.values())<=set(s["names"].tolist())
            if named:assert named==coords
            named=coords
    regional=read(name+"-regional.json")
    neighborhood={}
    for band in gs.ts.BANDS:
        rows=[r for c,s,r in gs.ts.pairs(regional,band) if s in named.values()]
        neighborhood[band]=dict(all=gs.summary(rows,arms),by_station={
            code:gs.summary([r for c,s,r in gs.ts.pairs(regional,band) if s==station],arms)
                                  for code,station in named.items()})
    decision={}
    for a in arms:
        better=all(matched[t][a]["wins"]>=matched[t]["prior"]["wins"] for t in ("whole","five"))
        m=matched["whole"]
        checks_a=dict(salt=checks[a]["safe"],water=checks[a]["safe_water"],
             local=neighborhood["whole"]["all"][a]["rmse"]<neighborhood["whole"]["all"]["prior"]["rmse"],
             regional=tab["all"][a]["rmse"]<=tab["all"]["prior"]["rmse"]+1e-8,
             competitor=better and m[a]["mean_rmse"][a]<=m["prior"]["mean_rmse"]["prior"]+1e-8)
        decision[a]=dict(passed=all(checks_a.values()),**checks_a)
        print(a,tab["all"][a],neighborhood["whole"]["all"][a],checks[a]["bands"]["whole-all"]["new"],
              matched["whole"][a]["wins"],matched["whole"][a]["mean_rmse"][a],decision[a])
    tab.update(closest=named,neighborhood=neighborhood,dsm2=matched,decision=decision)
    save(name+"-summary.json",tab)


if __name__=="__main__":
    scope=sys.argv[1]
    if scope=="network":network(sys.argv[2],sys.argv[3:])
    elif scope=="valve":
        paired("node-valve",CASES,[("vmin","vmint"),("vmin","vminswap")])
        paired("node-forms",["oct03"],[("vnorm","vnormt"),("vhead","vheadt")])
    elif scope=="newton":
        paired("node-newton",["oct03"],[(k,k+"t") for k in ("nbase","nhalf","nvector","nlate","nquarter")])
        paired("node-rest",["aug19","nov02"],[("nbase","nbaset")])
    elif scope=="adaptive":
        paired("adaptive",["oct03"],[(k,k+"t") for k in ("adiag","a80","a160","aunion","a2")],False)
    elif scope=="probe":
        paired("node-early",["oct03","aug19"],[("nbase","nbaset"),("vmin","vmint"),("vmin","vminswap")])
    else:raise ValueError(scope)
