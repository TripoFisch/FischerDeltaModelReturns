"""Verify every paired launch and quantify week-two gains and losses without tuning."""
from collections import defaultdict
from pathlib import Path
import json
import sys

import numpy as np

from grade_risk import (CONTROL,STATIONS,LOCATIONS,obs,load,scores_at,grouped,write,rows,saved)
from route_grade import NEEDS
from source_taper import DAYS,CASES,INPUT,ROUTES,MATCH,WINDOW,prior,compare,read,digest

HERE = Path(__file__).resolve().parent


def seal(history,historic,earlier,trial,out):
    prior(earlier)
    before = read(INPUT/"receipt.json")["inputs"]
    controls = read(CONTROL/"receipt.json")["locks"]
    ready,study = True,{}
    for d in DAYS:
        source = historic/(d+".npz")
        assert digest(source)==before[d]["digest"]
        for name in ("base","dsm","paired","coupled"):
            assert digest(history/(d+"-"+name+".npz"))==controls[d]["records"][name]["projection"]
        proof,original = saved(earlier,d+"-original")
        stress = {}
        for mode in WINDOW:
            title = d+"-"+mode
            item = read(trial/(title+".json"))
            assert item["day"]==d and item["member"]==mode
            assert item["water"]==CASES[d]["water_sha256"] and item["earlier"]==proof["prediction"]
            if item["completed"]:
                for key in (*MATCH,"unchanged"):
                    assert item[key]==proof[key]
                _,res = saved(trial,title)
                with np.load(source,allow_pickle=False) as archive:
                    assert compare(res,original,archive,mode)==item["same_steps"]
            else:
                assert item["failure"] and not item["valid"]
            ready &= item["valid"] and item["completed"]
            stress[mode] = item
        study[d] = stress
    receipt = dict(eligible=ready,records=study,original=digest(ROUTES/"receipt.json"),
                   inputs=digest(INPUT/"receipt.json"))
    out.mkdir(mode=0o700)
    (out/"receipt.json").write_text(json.dumps(receipt,indent=2,allow_nan=False)+"\n")
    return ready


def separate_offsets(d,part,models,truth):
    """Recalculate both stage conventions from the same matched pairs."""
    for r in part:
        if r["field"]!="stage" or r["period"]=="all":
            continue
        s,loc,name,period = (r[k] for k in ("station","location","method","period"))
        j = list(STATIONS).index(s)
        z = truth[s][:,1]
        model = models[name][loc][:,j,1]
        if name in WINDOW and period=="week1":
            np.testing.assert_array_equal(model[:672],models["base"][loc][:672,j,1])
        inside = slice(None,672) if period=="week1" else slice(672,None)
        ok = np.isfinite(z)
        full = model[ok]-z[ok]
        bias = float(full.mean())
        series = model[inside][ok[inside]]-z[inside][ok[inside]]
        assert len(series)==r["n"] and float(series.mean())==r["raw_bias"]
        old = series-bias
        formula = float(np.sqrt((old@old)/len(old)))
        assert formula==r["rmse"]
        new = series-series.mean()
        rms = float(np.sqrt((new@new)/len(new)))
        diff = float(series.mean())-bias
        check = abs(formula**2-rms**2-diff**2)
        assert check<1.e-10
        yield dict(start=d,station=s,location=loc,method=name,period=period,n=len(series),
                   global_offset=bias,local_offset=r["raw_bias"],fixed_rms=formula,within_rms=rms,
                   identity_error=check)


def indexed_offsets(offsets):
    return {(r["start"],r["station"],r["location"],r["method"],r["period"]):r for r in offsets}


def within(scored,offsets):
    values = indexed_offsets(offsets)
    for r in scored:
        if r["field"]=="stage" and r["period"]!="all":
            k = tuple(r[label] for label in ("start","station","location","method","period"))
            yield dict(r,rmse=values[k]["within_rms"])
        else:
            yield r


def decisions(pooled,strict_clock):
    table = {(r["site"],r["field"],r["period"],r["location"],r["span"],r["omitted"],r["method"]):r
             for r in pooled}
    overall = {}
    for mode in WINDOW:
        stops = defaultdict(set)
        changes = {}
        for ident,r in table.items():
            site,field,period,location,span,omitted,case = ident
            if case!=mode:
                continue
            old = table[*ident[:-1],"base"]
            assert old["n"]==r["n"] and old["starts"]==r["starts"]
            if period=="week1":
                for k in ("rmse","opposed","phase"):
                    if k=="rmse" and field=="stage" and not strict_clock and old[k]!=r[k]:
                        stops["first_week_stage_identity"].add(site)
                    else:
                        assert old[k]==r[k]
                continue
            delta = r["rmse"]-old["rmse"]
            strict = period=="week2" and span=="later" and field=="discharge" and site in NEEDS
            if delta>0. or (strict and delta==0.):
                stops[span+"_"+period+"_"+field].add(site)
            if field=="discharge" and r["opposed"]>old["opposed"]:
                stops[span+"_"+period+"_direction"].add(site)
            if period=="week2" and span=="later" and field=="discharge" and location=="USBR" and omitted=="all":
                changes[site] = dict(difference=delta,n=r["n"],dates=r["starts"])
        assert set(changes)<=set(STATIONS)
        if set(NEEDS)-set(changes):
            stops["missing"].update(set(NEEDS)-set(changes))
        overall[mode] = dict(eligible=not stops,later_week2=changes,
                             reasons={k:sorted(v) for k,v in stops.items()})
    return overall


def invariant(scored,offsets):
    differences = {}
    local = indexed_offsets(offsets)
    original = {(r["start"],r["station"],r["location"],r["field"],r["period"],r["method"]):r
                for r in rows(ROUTES/"starts.csv") if r["method"] in ("base","dsm","paired","coupled")}
    checks = 0
    reproduced = set()
    for r in scored:
        alt = r["method"] in WINDOW
        if alt and r["period"]!="week1":
            continue
        ident = tuple(r[k] for k in ("start","station","location","field","period"))
        key = (*ident,"base" if alt else r["method"])
        old = original[key]
        assert int(old["n"])==r["n"]
        if alt and r["field"]=="stage":
            prefix = r["start"],r["station"],r["location"]
            candidate = local[*prefix,r["method"],"week1"]
            prior_offset = local[*prefix,"base","week1"]
            assert candidate["within_rms"]==prior_offset["within_rms"]
            assert candidate["fixed_rms"]==r["rmse"]
            assert prior_offset["fixed_rms"]==float(old["rmse"])
            assert float(old["raw_bias"])==r["raw_bias"]
            differences.setdefault(r["method"],[]).append(r["rmse"]-float(old["rmse"]))
        else:
            assert float(old["rmse"])==r["rmse"]
        assert (old["supported"]=="True")==r["supported"]
        if r["field"]=="discharge":
            assert int(old["opposed"])==r["opposed"]
        if alt:
            checks += 1
        else:
            reproduced.add(key)
    assert reproduced==set(original)
    assert any(y!=0. for v in differences.values() for y in v)
    return dict(prefix_tests=checks,failed_original=True,
                stage={k:dict(n=len(v),changed=sum(y!=0. for y in v),
                              max_abs=max(map(abs,v))) for k,v in differences.items()})


def main(private,lab,history,historic,earlier,trial,out):
    if not seal(history,historic,earlier,trial,out):
        print("At least one hydraulic failure. Retain all receipts without scoring.")
        return
    fixed = {(r["start"],r["station"],r["location"],r["field"],r["method"],r["period"]):r
             for r in rows(CONTROL/"stations.csv")}
    scored,offsets = [],[]
    for d in DAYS:
        t,models = load(history,d)
        for mode in WINDOW:
            _,values = saved(trial,d+"-"+mode)
            np.testing.assert_array_equal(t,values["t"])
            models[mode] = {loc:values[loc] for loc in LOCATIONS}
        truth,flags = obs(d,t,private,lab)
        part = list(scores_at(d,t,models,truth,flags,fixed))
        offsets.extend(separate_offsets(d,part,models,truth))
        scored.extend(part)
    checks = invariant(scored,offsets)
    pooled = list(grouped(scored))
    additional = list(grouped(within(scored,offsets)))
    decision = dict(history=checks,original=decisions(pooled,False),
                    diagnostic=decisions(additional,True),promote=False)
    for name,batch in (("starts",scored),("pooled",pooled),("within",additional),("offsets",offsets)):
        write(out/(name+".csv"),batch)
    (out/"decision.json").write_text(json.dumps(decision,indent=2,allow_nan=False)+"\n")
    print("First-week checks",checks)
    for group in ("original","diagnostic"):
        print(group,{k:r["eligible"] for k,r in decision[group].items()})


if __name__=="__main__":
    main(*(Path(z) for z in sys.argv[1:]))
