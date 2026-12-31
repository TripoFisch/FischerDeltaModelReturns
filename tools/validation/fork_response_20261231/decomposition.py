"""Paired stage and discharge phasors, without learning a forecast correction."""
from itertools import permutations
from pathlib import Path
import json
import sys

import numpy as np

from branch_projection import (CHANNELS,DAYS,LOCATIONS,NAMES,read,weights)
from common_grade import obs
from common_water import STATIONS
from control import CASES,digest
from gate_check import write
from grade_projection import load
from pressure_terms import TIDE,DAYSCALE,WINDOWS

HERE = Path(__file__).resolve().parent
CONTROL = HERE.parent/"steamboat_projection_20261231"
ANCHORS = ("FPT","SDC")
BASIS = ("paired","extended")
LABELS = ("anchor","path","local")
FLOOR = 1.e-10


def positions(site):
    return LOCATIONS if site in CHANNELS else ("midpoint",)


def references(site):
    return [s for s in ANCHORS if s!=site]


def check_inputs(raw):
    source = read(CONTROL/"receipt.json")
    assert source["points"]==weights()
    for d in DAYS:
        recorded = source["locks"][d]
        for m in NAMES:
            saved = recorded["records"][m]
            file = raw/(d+"-"+m+".npz")
            assert saved==read(file.with_suffix(".json"))
            assert saved["projection"]==digest(file) and saved["exact"]
            assert saved["water"]==CASES[d]["water_sha256"]
    return source


def harmonic(clock,series,reference,basis):
    hours = (clock-reference)/3600.
    columns = [np.ones(len(hours)),*(func(2.*np.pi*hours/p)
                                    for p in (TIDE,DAYSCALE) for func in (np.cos,np.sin))]
    if basis=="extended":
        columns += [(hours-hours.mean())/np.ptp(hours),np.cos(np.pi*hours/6.),np.sin(np.pi*hours/6.)]
    matrix = np.stack(columns,axis=1)
    def fit(keep):
        design = matrix[keep]
        q,r = np.linalg.qr(design,mode="reduced")
        condition = np.linalg.cond(r)
        if not np.isfinite(condition) or condition>100.:
            return condition,None
        b = np.linalg.solve(r,q.T@series[keep])
        return condition,b[1]+1j*b[2]
    condition,value = fit(np.ones(len(hours),dtype=bool))
    omit = hours//24.
    blocks = np.unique(omit)
    others = []
    for block in blocks:
        cond,x = fit(omit!=block)
        if x is None or value is None:
            return dict(eligible=False,condition=float(max(cond,condition))),None,None
        others.append(x)
        condition = max(condition,cond)
    vectors = np.array(others)
    assert len(vectors)>=2
    radius = np.sqrt((len(vectors)-1)/len(vectors)*np.sum(abs(vectors-vectors.mean(axis=0))**2,axis=0))
    return dict(eligible=True,condition=float(condition),blocks=len(blocks)),value,radius


def decompose(observed,modeled):
    def parts(triple):
        q,z,a = triple
        result = np.array([a,z/a,q/z])
        np.testing.assert_allclose(result.prod(),q,rtol=1.e-12,atol=1.e-12)
        return result
    a,b = parts(observed),parts(modeled)
    permutation = np.zeros((6,3),dtype=complex)
    for row,order in enumerate(permutations(range(3))):
        levels = a.copy()
        for k in order:
            original = levels.prod()
            levels[k] = b[k]
            permutation[row,k] = levels.prod()-original
    vector = permutation.mean(axis=0)
    error = modeled[0]-observed[0]
    np.testing.assert_allclose(vector.sum(),error,rtol=1.e-10,atol=1.e-9)
    energy = float(abs(error)**2)
    share = np.real(vector*np.conj(error))
    phase = np.angle(b/a)
    factor = TIDE*60./(2.*np.pi)
    closure = float(np.angle(np.exp(1j*(phase.sum()-np.angle(modeled[0]/observed[0]))))*factor)
    assert abs(closure)<1.e-8 and np.isclose(share.sum(),energy,rtol=1.e-10,atol=1.e-9)
    result = dict(energy=energy,phase=float(np.angle(modeled[0]/observed[0])*factor),
                  ratio=float(abs(modeled[0]/observed[0])),phase_residual=closure,
                  vector_residual=float(abs(error-vector.sum())))
    for k,key in enumerate(LABELS):
        result[key+"_min"] = float(phase[k]*factor)
        result[key+"_ratio"] = float(abs(b[k]/a[k]))
        result[key+"_projection"] = float(share[k])
        result[key+"_share"] = None if energy<=FLOOR else float(share[k]/energy)
    return result


def synthetic():
    v = np.array([100.+20j,.25+.2j,.5-.13j])
    for k,mask in enumerate(((1,1,1),(1,1,0),(1,0,0))):
        adjusted = v.copy()
        adjusted[np.array(mask,dtype=bool)] *= 1.2*np.exp(-.8j)
        record = decompose(v,adjusted)
        for i,label in enumerate(LABELS):
            np.testing.assert_allclose(record[label+"_share"],float(k==i),atol=1.e-11)
    t = np.arange(1344)*900.
    expected = np.array([4.-1j,2.+2j,1.+4j])
    y = np.real(expected[None,:]*np.exp(-2j*np.pi*t[:,None]/3600./TIDE))
    keep = np.arange(len(t))%9!=3
    for basis in BASIS:
        meta,fit,radius = harmonic(t[keep],y[keep],0.,basis)
        assert meta["eligible"] and radius.max()<1.e-10
        np.testing.assert_allclose(fit,expected,rtol=1.e-12,atol=1.e-12)

def evaluate(private,lab,raw):
    counts,records = [],[]
    for d in DAYS:
        t,history = load(raw,d)
        assert d in DAYS and t[0]==CASES[d]["issue"]+900 and t[-1]==CASES[d]["last"]
        readings,_ = obs(d,t,private,lab)
        for s in STATIONS:
            j = list(STATIONS).index(s)
            measurements = np.column_stack([readings[s],*(readings[k][:,1] for k in ANCHORS)])
            support = np.isfinite(measurements).all(axis=1)
            n = int(support.sum())
            eligible = bool(n>=1008 and support[:672].any() and support[672:].any())
            counts.append(dict(start=d,station=s,n=n,week1=int(support[:672].sum()),eligible=eligible))
            if not eligible:
                continue
            for pos in positions(s):
                values = {}
                for m in NAMES:
                    signal = history[m][pos]
                    values[m] = np.column_stack([signal[:,j],*(signal[:,list(STATIONS).index(k),1] for k in ANCHORS)])
                data = np.column_stack([measurements,*values.values()])[support]
                assert np.isfinite(data).all()
                for basis in BASIS:
                    stats,peaks,radius = harmonic(t[support],data,t[0],basis)
                    for anchor in references(s):
                        columns = [0,1,2+ANCHORS.index(anchor)]
                        for k,m in enumerate(NAMES):
                            info = dict(start=d,n=n,station=s,position=pos,anchor=anchor,basis=basis,model=m)
                            actual = data[:,0]
                            prediction = values[m][support,0]
                            report = dict(**info,condition=stats["condition"],blocks=stats.get("blocks",0),
                                          rmse=float(np.mean((prediction-actual)**2)**.5))
                            if not stats["eligible"]:
                                records.append(dict(**report,eligible=False,stable=False,reason="ill conditioned"))
                                continue
                            source = peaks.reshape(-1,4)[:,columns][[0,k+1]]
                            uncertainty = radius.reshape(-1,4)[:,columns][[0,k+1]]
                            enough = bool(abs(source).min()>FLOOR)
                            strong = bool(enough and (abs(source)>2.*uncertainty).all())
                            for r,origin in enumerate(("seen","sim")):
                                for col,label in enumerate(("flow","stage","river")):
                                    report[origin+"_"+label] = float(abs(source[r,col]))
                                    report[origin+"_"+label+"_uncertainty"] = float(uncertainty[r,col])
                            reason = "weak amplitude" if enough else "numerical floor"
                            record = dict(**report,eligible=enough,stable=strong,reason="" if strong else reason)
                            if enough:
                                record.update(decompose(source[0],source[1]))
                            records.append(record)
    # Zero-amplitude series need an explicit row rather than a made-up phase.
    columns = list(dict.fromkeys(k for r in records for k in r))
    return counts,[{k:r.get(k) for k in columns} for r in records]


def grouped(records):
    index = {(r["station"],r["position"],r["anchor"],r["basis"],r["model"],r["start"]):r
             for r in records}
    assert len(index)==len(records)
    for site in STATIONS:
        for period,days in WINDOWS.items():
            for model in NAMES:
                combinations = [(site,pos,anchor,basis,model) for pos in positions(site)
                                for anchor in references(site) for basis in BASIS]
                stable = [d for d in days if all(index.get((*key,d),{}).get("stable") for key in combinations)]
                for key in combinations:
                    unrestricted = [d for d in days if index.get((*key,d),{}).get("eligible")]
                    for scope,dates in (("full",unrestricted),("stable",stable)):
                        for omitted in (["all",*stable] if scope=="stable" and len(stable)>1 else ["all"]):
                            selected = [d for d in dates if d!=omitted]
                            stats = dict(site=site,period=period,position=key[1],reference=key[2],fit=key[3],
                                         method=model,subset=scope,omitted=omitted,
                                         launches=len(selected),starts=" ".join(selected))
                            sample = [index[*key,d] for d in selected]
                            energy = sum(r["energy"] for r in sample)
                            n = sum(r["n"] for r in sample)
                            rmse = (sum(r["n"]*r["rmse"]**2 for r in sample)/n)**.5 if n else None
                            means = {}
                            for label in LABELS:
                                net = sum(r[label+"_projection"] for r in sample)
                                means[label] = net/energy if energy>FLOOR else None
                                means[label+"_minutes"] = (sum(abs(r[label+"_min"]) for r in sample)/
                                                           len(sample)) if sample else None
                            if energy>FLOOR:
                                assert abs(sum(means[k] for k in LABELS)-1.)<1.e-8
                            yield dict(**stats,n=n,rmse=rmse,energy=energy,**means)


def conclusion(summary):
    results = {}
    for site in STATIONS:
        k = results[site] = {}
        for period in WINDOWS:
            choices = k[period] = {}
            for model in NAMES:
                available = [r for r in summary if r["site"]==site and r["period"]==period and
                             r["method"]==model and r["subset"]=="stable"]
                full = [r for r in available if r["omitted"]=="all"]
                sizes = {r["launches"] for r in full}
                assert len(sizes)==1
                n = sizes.pop()
                assert len(full)==len(positions(site))*len(references(site))*len(BASIS)
                clear = n>1 and len(references(site))==2
                winner = []
                if clear:
                    for key in LABELS:
                        if all(r[key] is not None and r[key]>.5 and
                               all(r[key]>r[m] for m in LABELS if m!=key) for r in available):
                            winner.append(key)
                choices[model] = dict(supported=n,anchors=len(references(site)),dominant=winner)
    return results


def main(private,lab,raw,out):
    synthetic()
    source = check_inputs(raw)
    out.mkdir(mode=0o700)
    receipt = dict(archive=digest(CONTROL/"receipt.json"),
                   forecasts={d:{k:v["projection"] for k,v in x["records"].items()}
                              for d,x in source["locks"].items()})
    (out/"receipt.json").write_text(json.dumps(receipt,indent=2)+"\n")
    counts,trials = evaluate(private,lab,raw)
    pools = list(grouped(trials))
    write(out/"support.csv",counts)
    write(out/"factors.csv",trials)
    write(out/"pooled.csv",pools)
    decisions = conclusion(pools)
    (out/"decision.json").write_text(json.dumps(decisions,indent=2,allow_nan=False)+"\n")
    print("Completed all common phase comparisons without adjusting a forecast.")


if __name__=="__main__":
    main(*(Path(p) for p in sys.argv[1:]))
