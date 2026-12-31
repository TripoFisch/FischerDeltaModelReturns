"""Resolve the remaining variance of paired model errors without changing a prediction."""
from pathlib import Path
import json
import sys

import numpy as np

from common_grade import obs
from common_water import STATIONS
from control import DAYS, digest
from gate_check import write

TIDE = 12.4206
DAYSCALE = 23.9345
WINDOWS = {"prior":DAYS[:2],"later":DAYS[2:]}
COMPONENTS = ("mean","twice_daily","daily","remainder")
PAIRS = (("FPT","SUT"),("SUT","MIR"),("FPT","SSS"),("SSS","SDC"))
RIVER = ("FPT","SUT","SSS","SDC")


def resolve(clock, truth, model, stage):
    # Each band is orthogonal on the finite, actually sampled clock.
    t = (clock-clock[0])/3600.
    times = np.column_stack([np.ones(len(t)), *(f(2.*np.pi*t/p) for p in (TIDE,DAYSCALE)
                                                for f in (np.cos,np.sin))])
    q,r = np.linalg.qr(times,mode="reduced")
    assert np.linalg.cond(r)<1.e4
    x = model-truth
    bias = float(x.mean())
    if stage:
        x = x-bias
    terms = q.T@x
    left = x-q@terms
    blocks = np.array([terms[0]**2,terms[1:3]@terms[1:3],terms[3:5]@terms[3:5],left@left])
    total = float(x@x)
    np.testing.assert_allclose(total,blocks.sum(),rtol=1.e-10,atol=1.e-9)
    parameters = np.linalg.solve(r,q.T@np.column_stack([truth,model]))
    cos,sin = parameters[1:3]
    magnitude = np.hypot(cos,sin)
    angle = np.arctan2(sin,cos)
    difference = angle[1]-angle[0]
    offset = np.arctan2(np.sin(difference),np.cos(difference))*TIDE/(2.*np.pi)
    return dict(n=len(t),sse=total,bias=bias,rmse=float(np.sqrt(total/len(t))),
                measured_twice_daily=float(magnitude[0]),model_twice_daily=float(magnitude[1]),
                model_late_hours=None if min(magnitude)<1.e-8 else float(offset),
                **{name+"_sse":float(v) for name,v in zip(COMPONENTS,blocks,strict=True)})


def read(path):
    return json.loads(path.read_bytes())


def available(previous, test):
    checks = {"reference":(), "solver":("split","tidal"), "spur":("plain","mapped")}
    allowed = ["base","dsm","center"]
    excluded = {}
    for key,folder in (("solver",previous),("spur",test)):
        proof = read(folder/"receipt.json")
        for mode in checks[key]:
            bad = []
            for d in DAYS:
                result = proof[d]["details"][mode]
                if not result["solver"] or not result.get("balances",True):
                    bad.append(d)
            if not bad:
                allowed.append(mode)
            else:
                excluded[mode] = bad
    return allowed,excluded


def predictions(day,solver,spur,allowed):
    paths = [p/(day+".npz") for p in (solver,spur)]
    for file in paths:
        receipt = read(file.parent/"receipt.json")[day]
        assert digest(file)==receipt["predictions"]
    with np.load(paths[0],allow_pickle=False) as first, np.load(paths[1],allow_pickle=False) as second:
        for k in ("t","base","dsm","center"):
            np.testing.assert_array_equal(first[k],second[k])
        regimes = {m:(first if m in first.files else second)[m] for m in allowed}
        return first["t"],regimes


def targets(observed,regimes):
    names = list(STATIONS)
    for j,s in enumerate(names):
        for col,k in enumerate(("discharge","stage")):
            yield s,k,observed[s][:,col],{m:v[:,j,col] for m,v in regimes.items()}
    for left,right in PAIRS:
        target = observed[left][:,1]-observed[right][:,1]
        fields = {m:v[:,names.index(left),1]-v[:,names.index(right),1] for m,v in regimes.items()}
        yield left+"-"+right,"head",target,fields


def rows(day,time,observed,regimes,log):
    for s,k,target,fields in targets(observed,regimes):
        ok = np.isfinite(target)
        assert all(np.isfinite(a).all() for a in fields.values())
        n = int(ok.sum())
        include = n>=1008 and ok[:672].any() and ok[672:].any()
        log.append(dict(day=day,station=s,field=k,n=n,eligible=bool(include)))
        if not include:
            continue
        for m,a in fields.items():
            detail = resolve(time[ok],target[ok],a[ok],k!="discharge")
            yield dict(day=day,station=s,field=k,method=m,**detail)


def recent(a, use):
    n = np.convolve(use.astype(float),np.ones(100),mode="valid")
    result = []
    for col in a.T:
        totals = np.convolve(np.where(use,col,0.),np.ones(100),mode="valid")
        result.append(np.divide(totals,n,out=np.full_like(totals,np.nan),where=n>=95.))
    return np.column_stack(result)


def budget(day,records,regimes,flags):
    raw = np.column_stack([records[s][:,0] for s in RIVER])
    columns = [list(STATIONS).index(s) for s in RIVER]
    use = np.isfinite(raw).all(axis=1)
    measured = recent(raw,use)
    valid = np.isfinite(measured).all(axis=1) & use[99:] & flags["SUT"][99:]
    flow = regimes["base"][99:,columns[1],0]
    missed = valid & (abs(flow)>5.) & (flow*raw[99:,1]<0.)
    for method,model in regimes.items():
        simulated = recent(model[:,columns,0],use)
        now = model[99:,columns[1],0]
        phantoms = (abs(now)>5.) & (now*raw[99:,1]<0.)
        for name,good in (("all",valid),("untreated_sign_misses",missed)):
            count = int(good.sum())
            row = dict(day=day,method=method,group=name,n=count,opposed=int(phantoms[good].sum()))
            for k,data in (("measured",measured),("model",simulated),("bias",simulated-measured)):
                if count:
                    v = data[good].mean(axis=0)
                    values = [*v,v[1]+v[2],v[0]-sum(v[1:])]
                else:
                    values = [None]*6
                for s,value in zip((*RIVER,"branches","remainder"),values,strict=True):
                    row[k+"_"+s] = value
            yield row


def pooled(scores):
    for group,days in WINDOWS.items():
        keys = sorted({(r["station"],r["field"],r["method"]) for r in scores if r["day"] in days})
        for s,k,m in keys:
            selected = [r for r in scores if r["day"] in days and
                        (r["station"],r["field"],r["method"])==(s,k,m)]
            n = sum(r["n"] for r in selected)
            total = sum(r["sse"] for r in selected)
            fields = dict(period=group,station=s,field=k,method=m,n=n,rmse=np.sqrt(total/n),
                          starts=" ".join(r["day"] for r in selected))
            for name in COMPONENTS:
                value = sum(r[name+"_sse"] for r in selected)
                fields[name+"_fraction"] = value/total if total else None
                fields[name+"_rms"] = np.sqrt(value/n)
            yield fields


def run(private,lab,solver,spur,out):
    allowed, failures = available(solver,spur)
    log,details,water = [],[],[]
    for day in DAYS:
        t,regimes = predictions(day,solver,spur,allowed)
        truth,flags = obs(day,t,private,lab)
        details.extend(rows(day,t,truth,regimes,log))
        water.extend(budget(day,truth,regimes,flags))
    out.mkdir(mode=0o700)
    for name,table in (("support",log),("terms",details),("water",water),("pooled",list(pooled(details)))):
        write(out/(name+".csv"),table)
    (out/"methods.json").write_text(json.dumps(dict(included=allowed,excluded=failures),indent=2)+"\n")


if __name__=="__main__":
    run(*(Path(p) for p in sys.argv[1:]))
