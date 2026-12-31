"""Keep placement, time weighting and exact old chord evidence distinct."""
from pathlib import Path
from unittest.mock import patch
import json
import sys

import numpy as np

import grade_projection
import grade_transfer
import fourpt
from common_grade import obs,detail
from gate_check import write
from grade_sections import rows
from island_grade import PERIODS,FIELDS
from pressure_terms import resolve
from shape_histories import (AXES,CASES,CHANNELS,CONTROL,DAYS,LOCATIONS,MODELS,NAMES,SHAPES,
                             STATIONS,digest,read)

MASKS = ("full","undivided")
ARMS = tuple(CHANNELS)


def verify_records(proof):
    known = read(CONTROL/"receipt.json")["locks"]
    geometry = fourpt.HERE/"receipt.json"
    assert read(geometry)["eligibility"]["continuous"]
    assert set(proof)==set(DAYS)
    usable = []
    for m in MODELS:
        valid = True
        for day in DAYS:
            current = proof[day][m]
            assert current["day"]==day and current["method"]==m
            assert current["water"]==CASES[day]["water_sha256"]
            assert current["geometry"]==digest(geometry)
            old = known[day]["records"][m if m in NAMES else "coupled"]
            assert current["control"]==old["projection"]
            if m in NAMES:
                assert current["exact"]
            valid &= current["solver"] and current["balances"]
            if not current["solver"]:
                continue
            assert current["rows"]==known[day]["n"]
            assert current["sampled_divisions"]<=current["divisions"]
            if m in SHAPES:
                assert set(current["transfer"])==set(ARMS)
                for row in current["transfer"].values():
                    assert abs(row["error"])<1.e-8 and abs(row["correction_m"])<=.02
            if m!="dsm":
                assert set(current["arms"])==set(ARMS)
                for site in ARMS:
                    record = current["arms"][site]
                    close = record["final_m3"]-record["initial_m3"]-record["net_in_m3"]
                    assert abs(close-record["total_error_m3"])<1.e-4
                    if current["balances"]:
                        assert record["minimum_m3"]>0. and record["error_fraction"]<.001
        if valid:
            usable.append(m)
    assert set(NAMES).issubset(usable)
    return usable


def seal(raw,out):
    details = {}
    for d in DAYS:
        details[d] = {}
        for m in MODELS:
            path = raw/(d+"-"+m+".json")
            record = read(path)
            if record["solver"]:
                assert digest(path.with_suffix(".npz"))==record["prediction"]
            else:
                assert not path.with_suffix(".npz").exists() and record["failure"]
            details[d][m] = record
    eligible = verify_records(details)
    out.mkdir(mode=0o700)
    result = dict(details=details,eligible=eligible)
    (out/"receipt.json").write_text(json.dumps(result,indent=2,allow_nan=False)+"\n")
    return eligible


def panels(day,methods,raw):
    collection = {}
    times = None
    for name in methods:
        file = raw/(day+"-"+name+".npz")
        with np.load(file,allow_pickle=False) as saved:
            if times is None:
                times = saved["t"]
                divided = np.zeros_like(times,dtype=bool)
            np.testing.assert_array_equal(saved["t"],times)
            divided |= saved["subdivided"]
            scope = {}
            for loc in LOCATIONS:
                weights = saved[loc]
                assert np.isfinite(weights).all()
                assert weights.shape==(len(AXES),len(times),len(STATIONS),2)
                np.testing.assert_array_equal(weights[1,:,:,1],weights[2,:,:,1])
                scope[loc] = weights
        for site in STATIONS:
            if site in ARMS:
                continue
            j = list(STATIONS).index(site)
            for block in scope.values():
                for view in block:
                    np.testing.assert_array_equal(view[:,j],scope["midpoint"][0,:,j])
        collection[name] = scope
    return times,divided,collection


def evaluate(private,lab,raw,methods):
    old = {(r["location"],r["station"],r["method"],r["start"],r["period"],r["field"]):r
           for r in rows(CONTROL/"stations.csv")}
    reports,waves,division = [],[],[]
    for d in DAYS:
        t,divided,panel = panels(d,methods,raw)
        division.append(dict(day=d,points=len(t),subdivisions=int(divided.sum())))
        truth,flags = obs(d,t,private,lab)
        for mask in MASKS:
            discard = divided if mask=="undivided" else np.zeros_like(divided)
            reference = {s:v.copy() for s,v in truth.items()}
            for array in reference.values():
                array[discard] = np.nan
            sign = {s:(v & ~discard) for s,v in flags.items()}
            for j,axis in enumerate(AXES):
                for place in LOCATIONS:
                    prediction = {m:fields[place][j] for m,fields in panel.items()}
                    for row in detail(d,prediction,reference,sign):
                        s,field,m = row["station"],row["field"],row["method"]
                        if s not in ARMS:
                            if j or place!="midpoint" or row["period"]!="all":
                                continue
                            reports.append(dict(mask=mask,axis="fixed",location="fixed",**row))
                            continue
                        if mask=="full" and axis=="chord" and m in NAMES:
                            prior = old[place,s,m,d,row["period"],field]
                            assert row["rmse"]==float(prior["rmse"]) and row["n"]==int(prior["n"])
                            assert str(row["supported"])==prior["supported"]
                        if axis=="instant" and field=="stage":
                            continue
                        reports.append(dict(mask=mask,axis=axis,location=place,**row))
                        if row["period"]!="all" or not row["supported"] or field!="discharge":
                            continue
                        i = list(STATIONS).index(s)
                        y,x = reference[s][:,0],prediction[m][:,i,0]
                        paired = np.isfinite(y)
                        result = resolve(t[paired],y[paired],x[paired],False)
                        waves.append(dict(mask=mask,axis=axis,location=place,start=d,
                                          station=s,field=field,method=m,**result))
    return reports,waves,division


def pooled(records):
    rows = [r for r in records if r["period"]=="all"]
    with patch.object(grade_transfer,"PERIODS",PERIODS):
        for mask in MASKS:
            for axis in (*AXES,"fixed"):
                candidates = [r for r in rows if r["mask"]==mask and r["axis"]==axis]
                for loc in (LOCATIONS if axis!="fixed" else ("fixed",)):
                    subset = [r for r in candidates if r["location"]==loc]
                    for row in grade_transfer.pooled(subset):
                        yield dict(mask=mask,axis=axis,location=loc,**row)


def omitting(records,waves,methods):
    with (patch.object(grade_projection,"NAMES",methods),
          patch.object(grade_projection,"PERIODS",{k:v for k,v in PERIODS.items() if k!="six"})):
        for mask in MASKS:
            for axis in AXES:
                scores = [r for r in records if r["mask"]==mask and r["axis"]==axis]
                phases = [r for r in waves if r["mask"]==mask and r["axis"]==axis]
                for row in grade_projection.omitting(scores,phases):
                    yield dict(mask=mask,axis=axis,**row)


def comparison(data,methods):
    index = {(r["mask"],r["axis"],r["location"],r["period"],r["field"],r["station"],r["method"]):r
             for r in data}
    controls = [k for k in ("coupled","grid","paired","base","dsm") if k in methods]
    for mask in MASKS:
        for loc in LOCATIONS:
            for field in FIELDS:
                for m in methods:
                    for old in controls:
                        if old==m:
                            continue
                        deltas = {}
                        n = 0
                        signs = 0
                        for s in STATIONS:
                            a,b = ("local",loc) if s in ARMS else ("fixed","fixed")
                            x,y = (index[mask,a,b,"later",field,s,key] for key in (m,old))
                            assert x["starts"]==y["starts"] and x["n"]==y["n"]
                            n += x["n"]
                            deltas[s] = x["rmse"]-y["rmse"]
                            if x["opposed"] is not None:
                                signs += max(0,x["opposed"]-y["opposed"])
                        losses = [s for s,v in deltas.items() if v>0.]
                        wins = [s for s,v in deltas.items() if v<0.]
                        yield dict(mask=mask,location=loc,field=field,method=m,reference=old,n=n,
                                   losses=len(losses),wins=len(wins),worse=" ".join(losses),
                                   better=" ".join(wins),extra_opposed=signs,**deltas)


def decision(omitted,network,methods):
    keys = {(r["mask"],r["axis"],r["location"],r["period"],r["site"],r["method"],r["omitted"]):r
            for r in omitted}
    results = {}
    for m in SHAPES:
        if m not in methods:
            results[m] = dict(numerical=False,advance=False)
            continue
        conditions = {"paired_grid":m=="grid" or "grid" in methods}
        controls = [q for q in ("coupled","grid","base","dsm","paired") if q!=m and q in methods]
        for old in controls:
            views = [r for r in network if r["method"]==m and r["reference"]==old]
            assert len(views)==len(LOCATIONS)*len(FIELDS)*len(MASKS)
            for field in FIELDS:
                portion = [r for r in views if r["field"]==field]
                conditions[old+"_"+field] = all(r["losses"]==0 for r in portion)
                if field=="discharge":
                    conditions[old+"_sign"] = all(r["extra_opposed"]==0 for r in portion)
            for site in ARMS:
                for axis in AXES:
                    rows = [(k,v) for k,v in keys.items() if k[3]=="later" and k[4]==site
                            and k[5]==m and k[1]==axis]
                    assert len(rows)>=len(MASKS)*len(LOCATIONS)*3
                    for metric in ("rmse","phase_min"):
                        name = "_".join((old,site,axis,metric))
                        tests = []
                        for k,v in rows:
                            prior = keys[*k[:5],old,k[-1]]
                            assert prior["n"]==v["n"] and prior["starts"]==v["starts"]
                            if site=="SSS" and old in ("coupled","grid"):
                                tests.append(v[metric]<prior[metric])
                            else:
                                tests.append(v[metric]<=prior[metric])
                        conditions[name] = all(tests)
        results[m] = dict(numerical=True,checks=conditions,advance=all(conditions.values()))
    return results


def main(private,lab,raw,out):
    methods = seal(raw,out)
    records,waves,divisions = evaluate(private,lab,raw,methods)
    results = list(pooled(records))
    omitted = list(omitting(records,waves,methods))
    network = list(comparison(results,methods))
    checks = decision(omitted,network,methods)
    (out/"decision.json").write_text(json.dumps(checks,indent=2)+"\n")
    for file,data in (("starts",records),("waves",waves),("clock",divisions),("pooled",results),
                      ("omissions",omitted),("network",network)):
        write(out/(file+".csv"),data)
    print({k:v["advance"] for k,v in checks.items()})


if __name__=="__main__":
    main(*(Path(p) for p in sys.argv[1:]))
