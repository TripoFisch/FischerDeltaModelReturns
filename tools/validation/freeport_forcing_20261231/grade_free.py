"""Separate forcing, storage and measurement error with matched quarter hours."""
from collections import defaultdict
from pathlib import Path
import json
import sys

import numpy as np

from common_grade import obs
from common_water import STATIONS
from freeport import DAYS,CASES,CONTROL,CFS,MODELS,MINIMUM,read,digest,GROUPS
from gate_check import write

HERE = Path(__file__).resolve().parent
STEPS = (-144,-12,-3,-1,0,1,3,12,144)
WEEKS = {"whole":slice(None),"week1":slice(0,672),"week2":slice(672,None)}


def seal(raw,cuts,out):
    proof = read(cuts/"cuts.json")
    locks = {}
    for d in DAYS:
        card = read(raw/(d+".json"))
        assert card["digest"]==digest(raw/(d+".npz")) and card["water"]==CASES[d]["water_sha256"]
        for method in MODELS[:2]:
            narrow = proof[d][method]
            assert narrow["reduced"] and narrow["wide_absolute"]
            checks = card["closure"][method]
            corners = [name for name,r in checks.items() if not r["passed"]]
            assert corners==(["node703"] if method=="base" else [])
        locks[d] = card
    out.mkdir(mode=0o700)
    (out/"receipt.json").write_text(json.dumps(dict(inputs=locks,checks=proof),indent=2,allow_nan=False)+"\n")


def averages(array,valid):
    n = 100
    cumulative = np.r_[0,np.cumsum(np.where(valid,array,0.))]
    counts = np.r_[0,np.cumsum(valid)]
    index = (counts[n:]-counts[:-n])==n
    mean = ((cumulative[n:]-cumulative[:-n])/n)[index]
    high = array[n-1:][index]-mean
    return mean,high


def fields(array,valid):
    return (array[valid],*averages(array,valid))


def rms(y):
    return float(np.mean(y*y)**.5)


def score(y,x):
    assert np.isfinite(y+x).all() and len(y)>0
    return dict(n=len(y),observed=float(y.mean()),estimated=float(x.mean()),
                bias=float((x-y).mean()),rms=rms(x-y),observed_sd=float(np.std(y)),model_sd=float(np.std(x)),
                observed_range=float(np.ptp(y)),model_range=float(np.ptp(x)),
                opposed=int(((abs(y)>5.) & (abs(x)>5.) & (y*x<0.)).sum()))


def extension(past,steps):
    assert len(past)==300 and np.isfinite(past).all()
    a = np.full(steps,past[-1])
    b = np.full(steps,np.mean(past))
    c = np.resize(past,steps)
    return dict(hold=a,average=b,repeat=c)


def alternatives(data,name):
    t,clock = data["t"],data["clock"]
    positions = np.searchsorted(clock,t)
    np.testing.assert_array_equal(clock[positions],t)
    issue = int(positions[0]-2)
    assert issue==300 and t[0]-clock[issue-1]==900
    rate = data[name+"_boundary"]
    target = data[name+"_meter"]
    ext = extension(rate[:issue],len(rate)-issue)
    original = rate[positions]
    native = target[positions]
    np.testing.assert_array_equal(native,data[name])
    fixed = dict(station=native,location=data[name+"_location"][positions],source=original,
                 negative=-native,small_unit=native*CFS,large_unit=native/CFS)
    for k in GROUPS:
        values = ext[k][positions-issue]
        fixed["source_"+k] = values
        fixed["estimate_"+k] = native+values-original
    for length in (12,96,100):
        # A trailing average at the source, without any future rates.
        acc = np.r_[0.,np.cumsum(rate)]
        n = length*3
        average = (acc[positions+1]-acc[positions+1-n])/n
        fixed["source_window_"+str(length)] = average
    return fixed


def shifts(data,name):
    t,clock = data["t"],data["clock"]
    indices = np.searchsorted(clock,t)
    ready = (indices+min(STEPS)>=300) & (indices+max(STEPS)<len(clock))
    cases = {}
    for k in STEPS:
        for tag in ("meter","boundary"):
            field = np.full(len(t),np.nan)
            field[ready] = data[name+"_"+tag][indices[ready]+k]
            cases[tag+"_"+str(k)] = field
    return ready,cases


def equality(data,name):
    t,clock = data["t"],data["clock"]
    ix = np.searchsorted(clock,t)
    terms = {k:data[name+"_"+k][ix] for k in ("boundary","side","storage","numerical")}
    w = terms["boundary"]+terms["side"]-terms["storage"]-terms["numerical"]
    np.testing.assert_allclose(w,data[name],atol=1.e-9,rtol=0.)
    return terms

def records(day,t,observed,data,history):
    points,account,stage,forcing = [],[],[],[]
    y,z = observed["FPT"].T
    supported = np.isfinite(y).sum()>=MINIMUM and all(np.isfinite(a).any() for a in (y[:672],y[672:]))
    index = list(STATIONS).index("FPT")
    ix = np.searchsorted(data["clock"],t)
    for method in MODELS:
        original = history/(day+"-"+method+".npz")
        proof = read(CONTROL/"receipt.json")["locks"][day]["records"][method]
        assert proof["projection"]==digest(original)
        with np.load(original,allow_pickle=False) as f:
            np.testing.assert_array_equal(f["t"],t)
            np.testing.assert_array_equal(f["midpoint"][:,index,0],data[method])
            level = f["midpoint"][:,index,1]
        if method in MODELS[:2]:
            raw = alternatives(data,method)
            available,shifted = shifts(data,method)
            links = equality(data,method)
        else:
            raw = {"station":data[method]}
        for week,w in WEEKS.items():
            meta = dict(day=day,method=method,week=week,supported=bool(supported))
            yes = np.isfinite(z[w])
            if yes.any():
                err = level[w][yes]-z[w][yes]
                stage.append(dict(**meta,n=int(yes.sum()),mean_offset_m=float(err.mean()),
                                  centered_m=rms(err-err.mean())))
            if method in MODELS[:2]:
                source = links["boundary"][w]
                # Plateaus use true repeated samples, without rounding the rate.
                edges = np.r_[0,np.flatnonzero(np.diff(source)!=0.)+1,len(source)]
                forcing.append(dict(**meta,n=len(source),mean=float(source.mean()),
                                   initial=float(source[0]),final=float(source[-1]),
                                   min=float(source.min()),max=float(source.max()),
                                   flat_max_h=float(np.max(np.diff(edges))*.25),
                                   final_flat_h=float((len(source)-edges[-2])*.25),
                                   maximum_step=float(abs(np.diff(source)).max()),
                                   repeat_day=int((source[96:]==source[:-96]).sum()),
                                   mean_input=float(data["raw"][ix[w]+1].mean())))
            for scope in ("full","shift"):
                if scope=="shift" and method not in MODELS[:2]:
                    continue
                good = np.isfinite(y[w])
                models = raw
                if scope=="shift":
                    good &= available[w]
                    models = shifted
                truth = fields(y[w],good)
                series = {k:fields(v[w],good) for k,v in models.items()}
                for j,band in enumerate(("raw","mean25","departure")):
                    goal = truth[j]
                    if not len(goal):
                        continue
                    for k,v in series.items():
                        points.append(dict(**meta,scope=scope,quantity=k,band=band,**score(goal,v[j])))
                    if scope=="full" and method in MODELS[:2]:
                        parts = {k:fields(v[w],good)[j] for k,v in links.items()}
                        error = series["station"][j]-goal
                        terms = np.column_stack([parts["boundary"]-goal,parts["side"],
                                                 -parts["storage"],-parts["numerical"]])
                        np.testing.assert_allclose(error,terms.sum(axis=1),atol=1.e-8,rtol=0.)
                        projected = error@terms/(error@error)
                        assert abs(projected.sum()-1.)<1.e-9
                        r = dict(**meta,band=band,n=len(error),bias=float(error.mean()),rms=rms(error))
                        for k,key in enumerate(("supply","lateral","storage","closure")):
                            r[key+"_mean"] = float(terms[:,k].mean())
                            r[key+"_rms"] = rms(terms[:,k])
                            r[key+"_share"] = float(projected[k])
                        account.append(r)
    return points,account,stage,forcing


def pooled(results):
    groups = defaultdict(list)
    for row in results:
        if row["supported"]:
            groups[tuple(row[k] for k in ("method","week","scope","quantity","band"))].append(row)
    for key,records in groups.items():
        for phase,dates in (("earlier",DAYS[:2]),("later",DAYS[2:])):
            selected = [r for r in records if r["day"] in dates]
            if not selected:
                continue
            n = sum(r["n"] for r in selected)
            label = dict(zip(("method","week","scope","quantity","band"),key,strict=True))
            yield dict(**label,period=phase,starts=" ".join(r["day"] for r in selected),n=n,
                       rms=(sum(r["n"]*r["rms"]**2 for r in selected)/n)**.5,
                       bias=sum(r["n"]*r["bias"] for r in selected)/n,
                       opposed=sum(r["opposed"] for r in selected))


def decision(results):
    lookup = {(r["day"],r["method"],r["week"],r["scope"],r["band"],r["quantity"]):r
              for r in results if r["supported"]}
    tests = defaultdict(list)
    for k,r in lookup.items():
        day,method,week,scope,band,quantity = k
        if scope=="shift":
            key = quantity.split("_")[0]+"_0"
        elif quantity.startswith("source_"):
            key = "source"
        else:
            key = "station"
        if quantity==key:
            continue
        original = lookup[*k[:-1],key]
        assert original["n"]==r["n"]
        tests[quantity].append(r["rms"]-original["rms"])
    return {k:dict(comparisons=len(x),improved=sum(v<0. for v in x),worse=sum(v>0. for v in x),
                   all_better=all(v<0. for v in x)) for k,x in tests.items()}


def main(private,lab,history,raw,cuts,out):
    seal(raw,cuts,out)
    starts,balance,stages,sources = [],[],[],[]
    for day in DAYS:
        with np.load(raw/(day+".npz"),allow_pickle=False) as f:
            data = {k:f[k] for k in f.files}
        t = data["t"]
        assert t[0]>CASES[day]["issue"] and t[-1]==CASES[day]["last"]
        truth,_ = obs(day,t,private,lab)
        groups = records(day,t,truth,data,history)
        for collection,batch in zip((starts,balance,stages,sources),groups,strict=True):
            collection.extend(batch)
    results = decision(starts)
    for k,items in (("starts",starts),("pooled",list(pooled(starts))),("terms",balance),
                    ("levels",stages),("forcing",sources)):
        write(out/(k+".csv"),items)
    (out/"decision.json").write_text(json.dumps(results,indent=2,allow_nan=False)+"\n")
    print("Improvements surviving all starts, weeks, models and bands:",[k for k,v in results.items() if v["all_better"]])


if __name__=="__main__":
    main(*(Path(k) for k in sys.argv[1:]))
