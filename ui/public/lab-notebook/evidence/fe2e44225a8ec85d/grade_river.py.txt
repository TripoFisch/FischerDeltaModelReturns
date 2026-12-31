"""Measure simultaneous river budgets and projections on the two sloughs' shared error."""
from collections import defaultdict
from pathlib import Path
import json
import sys

import numpy as np

from audit_river import (CASES,CONTROL,DAYS,LOCATIONS,NAMES,PATHS,STATIONS_USED,TAGS,read,digest)
from common_grade import obs
from decomposition import harmonic,BASIS
from gate_check import write
from island_grade import PERIODS

HERE = Path(__file__).resolve().parent
UPPER = ("FPT","SDC","SUT","SSS")
LOWER = ("SDC","DLC","GSS","GES")
SECTIONS = {"upper":UPPER,"lower":LOWER}
EFFECTS = ("upstream","continuation","account")
SCALES = ("raw","mean25",*BASIS)
FIELDS = ("error",*EFFECTS,"target","measured","model_residual","apparent")
GROUPS = (("upper","flow"),("upper","stage"),("lower","flow"))


def seal(raw,out):
    records = {}
    graph = None
    controls = read(CONTROL/"receipt.json")["locks"]
    for d in DAYS:
        records[d] = {}
        for m in NAMES:
            card = raw/(d+"-"+m+".json")
            rec = read(card)
            assert rec["day"]==d and rec["method"]==m
            assert digest(card.with_suffix(".npz"))==rec["digest"]
            assert rec["control"]==controls[d]["records"][m]["projection"]
            assert rec["water"]==CASES[d]["water_sha256"]
            assert rec["steps"]==3*controls[d]["n"]
            if graph is None:
                graph = rec["graph"]
            assert rec.pop("graph")==graph
            records[d][m] = rec
    out.mkdir(mode=0o700)
    receipt = dict(records=records,graph=graph)
    (out/"receipt.json").write_text(json.dumps(receipt,allow_nan=False,indent=2)+"\n")
    return records


def paired(raw,day):
    common = None
    saved = {}
    for m in NAMES:
        with np.load(raw/(day+"-"+m+".npz"),allow_pickle=False) as f:
            if common is None:
                common = f["t"]
            np.testing.assert_array_equal(f["t"],common)
            saved[m] = {k:f[k] for k in f.files if k!="t"}
    assert np.all(np.diff(common)==900) and common[0]==CASES[day]["issue"]+900
    return common,saved


def field_order(path,model,observed,account):
    # Flow error of the last two channels together, with all rates downstream positive.
    assert tuple(PATHS[path][1])==SECTIONS[path]
    a,b,c,d = model.T
    y,z,h,k = observed.T
    apparent = y-z-h-k
    residual = a-b-c-d
    np.testing.assert_allclose(residual,account[:,-1],atol=1.e-9,rtol=0.)
    result = np.column_stack([c+d-h-k,a-y,z-b,apparent-residual,c+d,h+k,
                              residual,apparent,account])
    np.testing.assert_allclose(result[:,0],result[:,1:4].sum(axis=1),atol=1.e-9,rtol=0.)
    return result


def means(data,valid):
    n = 100
    cumulative = np.r_[0,np.cumsum(valid.astype(int))]
    selected = cumulative[n:]-cumulative[:-n]==n
    z = np.where(valid[:,None],data,0.)
    steps = np.vstack([np.zeros(z.shape[1]),np.cumsum(z,axis=0)])
    return ((steps[n:]-steps[:-n])/n)[selected]


def vector(values):
    a = np.asarray(values)
    assert len(a)>0 and np.isfinite(a).all()
    np.testing.assert_allclose(a[:,0],a[:,1:4].sum(axis=1),atol=1.e-8,rtol=0.)
    return dict(n=len(a),**{name:float(x) for name,x in zip(
        ("norm",*EFFECTS),np.real(a[:,0].conj()@a[:,:4]),strict=True)})


def summarize(values):
    r = vector(values)
    for j,k in enumerate((*FIELDS,*TAGS)):
        v = values[:,j]
        r[k+"_rms"] = float(np.mean(abs(v)**2)**.5)
        r[k+"_mean"] = None if np.iscomplexobj(v) else float(v.mean())
    return r


def inspect_day(day,path,coverage,t,truth,pred,locks):
    sites = SECTIONS[path]
    cols = [STATIONS_USED.index(s) for s in sites]
    measured = np.column_stack([truth[s][:,0] for s in sites])
    valid = np.isfinite(measured).all(axis=1)
    if coverage=="stage":
        valid &= np.isfinite(truth["SUT"][:,1]) & np.isfinite(truth["SSS"][:,1])
    size = int(valid.sum())
    ready = bool(size>=1008 and valid[:672].any() and valid[672:].any())
    identity = dict(day=day,path=path,coverage=coverage)
    scope = dict(**identity,n=size,first_week=int(valid[:672].sum()),second_week=int(valid[672:].sum()),
                 eligible=ready,**{s:int(np.isfinite(truth[s][:,0]).sum()) if s in sites else None
                                    for s in STATIONS_USED})
    records = []
    if not ready:
        return scope,records
    for m in NAMES:
        for pos in LOCATIONS if path=="upper" else ("midpoint",):
            matrix = pred[m][pos][:,cols]
            account = pred[m][pos+"_"+path]
            keep = locks[m]["passes"][path]
            whole = field_order(path,matrix[valid],measured[valid],account[valid])
            data = np.zeros((len(t),whole.shape[1]))
            data[valid] = whole
            for period in ("full","week1","week2"):
                mask = valid.copy()
                if period=="week1":
                    mask[672:] = False
                if period=="week2":
                    mask[:672] = False
                tag = dict(**identity,method=m,location=pos,closed=keep,period=period)
                for k in SCALES:
                    if k=="raw":
                        arr = data[mask]
                    elif k=="mean25":
                        arr = means(data,mask)
                    elif period=="full":
                        check,coefficients,_ = harmonic(t[mask],data[mask],t[0],k)
                        assert check["eligible"]
                        arr = coefficients[None,:]
                    else:
                        continue
                    if len(arr):
                        records.append(dict(**tag,scale=k,**summarize(arr)))
    return scope,records

def rollup(items):
    bins = defaultdict(dict)
    for r in items:
        args = (r["path"],r["coverage"],r["location"],r["method"],r["period"],r["scale"])
        assert r["day"] not in bins[args]
        bins[args][r["day"]] = r
    for args,values in bins.items():
        path,coverage,pos,m,period,scale = args
        for span in ("prior","later"):
            keys = [k for k in PERIODS[span] if k in values]
            if not keys:
                continue
            cuts = ["none",*keys] if span=="later" and len(keys)>1 else ["none"]
            for cut in cuts:
                starts = [k for k in keys if k!=cut]
                group = [values[k] for k in starts]
                n = sum(r["n"] for r in group)
                v = sum(r["norm"] for r in group)
                assert v>0.
                fractions = {k:sum(r[k] for r in group)/v for k in EFFECTS}
                assert abs(sum(fractions.values())-1.)<1.e-9
                main = max(fractions,key=fractions.get)
                majority = [k for k in fractions if fractions[k]>.5]
                row = dict(path=path,coverage=coverage,location=pos,method=m,period=period,
                           scale=scale,span=span,omit=cut,starts=" ".join(starts),n=n,
                           closed=all(r["closed"] for r in group),leader=main,
                           unique=majority[0] if len(majority)==1 else "none",**fractions)
                for k in FIELDS:
                    for stat in ("mean","rms"):
                        name = k+"_"+stat
                        row[name] = None
                        if group[0][name] is None:
                            continue
                        if stat=="rms":
                            row[name] = (sum(r["n"]*r[name]**2 for r in group)/n)**.5
                        else:
                            row[name] = sum(r["n"]*r[name] for r in group)/n
                yield row


def conclusion(raw,summary,presence):
    decisions = {}
    for m in NAMES:
        for kind,scales in (("river",("raw","mean25")),("tide",BASIS)):
            rows = [r for r in raw if r["day"] in PERIODS["later"] and r["method"]==m and
                    r["path"]=="upper" and r["scale"] in scales]
            pooled = [r for r in summary if r["path"]=="upper" and r["span"]=="later" and
                      r["method"]==m and r["scale"] in scales]
            verdict = dict(starts=sorted(set(r["day"] for r in rows)),individual=len(rows),
                           combined=len(pooled),closed=all(r["closed"] for r in rows))
            accepted = set(EFFECTS)
            periods = 3 if kind=="river" else 1
            complete = True
            for mask in ("flow","stage"):
                dates = [r["day"] for r in presence if r["path"]=="upper" and r["coverage"]==mask
                         and r["day"] in PERIODS["later"] and r["eligible"]]
                sub = [r for r in rows if r["coverage"]==mask]
                complete &= len(dates)>=2 and len(sub)==len(dates)*len(LOCATIONS)*periods*len(scales)
            verdict["complete"] = complete
            for r in rows:
                accepted.intersection_update(k for k in EFFECTS if r[k]>.5*r["norm"])
            for r in pooled:
                accepted.intersection_update((r["unique"],))
            verdict["dominant"] = next(iter(accepted)) if complete and len(accepted)==1 else None
            decisions[m+"_"+kind] = verdict
    return decisions


def main(private,lab,raw,out):
    locks = seal(raw,out)
    records,presence = [],[]
    for day in DAYS:
        t,forecasts = paired(raw,day)
        truth,_ = obs(day,t,private,lab)
        for path,coverage in GROUPS:
            scope,trials = inspect_day(day,path,coverage,t,truth,forecasts,locks[day])
            presence.append(scope)
            records.extend(trials)
    summary = list(rollup(records))
    decisions = conclusion(records,summary,presence)
    (out/"decision.json").write_text(json.dumps(decisions,indent=2,allow_nan=False)+"\n")
    write(out/"coverage.csv",presence)
    if records:
        write(out/"windows.csv",records)
        write(out/"pooled.csv",summary)
    print(decisions)


if __name__=="__main__":
    main(*(Path(x) for x in sys.argv[1:]))
