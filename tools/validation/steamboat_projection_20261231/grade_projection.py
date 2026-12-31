"""Hold measured support fixed and quantify the full effect of relocating both meters."""
from collections import defaultdict
from pathlib import Path
from unittest.mock import patch
import json
import math
import sys

import numpy as np

from branch_projection import (CASES,CHANNELS,DAYS,EXPERIMENTS,LOCATIONS,MAPS,NAMES,
                               PRIOR,digest,read,weights)
from common_grade import detail,obs
from common_water import STATIONS
from gate_check import write
from grade_sections import rows
from island_grade import PERIODS,FIELDS
from pressure_terms import resolve
import grade_transfer


def load(raw,day):
    t = None
    models = {}
    movable = [list(STATIONS).index(k) for k in CHANNELS]
    fixed = [j for j in range(len(STATIONS)) if j not in movable]
    for key in NAMES:
        p = raw/(day+"-"+key+".npz")
        with np.load(p,allow_pickle=False) as saved:
            if t is None:
                t = saved["t"]
            np.testing.assert_array_equal(t,saved["t"])
            assert set(saved.files)=={"t",*LOCATIONS}
            models[key] = {place:saved[place] for place in LOCATIONS}
        for field in models[key].values():
            assert field.shape==(len(t),len(STATIONS),2) and np.isfinite(field).all()
            np.testing.assert_array_equal(field[:,fixed],models[key]["midpoint"][:,fixed])
    return t,models


def lock(raw,out):
    seals = read(PRIOR/"receipt.json")["details"]
    book = {}
    for day in DAYS:
        control = seals[day]
        by_model = {}
        for key in NAMES:
            receipt = raw/(day+"-"+key+".json")
            record = read(receipt)
            assert record["projection"]==digest(receipt.with_suffix(".npz"))
            assert record["day"]==day and record["model"]==key and record["exact"]
            assert record["water"]==CASES[day]["water_sha256"]
            assert record["weights"]==digest(MAPS/"coordinates.csv")
            if key in EXPERIMENTS:
                assert record["control"]==control[key]["projection"]
                assert record["balances"] and record["divided_steps"]==control[key]["divided_steps"]
            else:
                assert record["control"]==control["alternate"][key]
            by_model[key] = record
        t,_ = load(raw,day)
        assert np.all(np.diff(t)==900) and t[0]>CASES[day]["issue"] and t[-1]<=CASES[day]["last"]
        book[day] = dict(n=len(t),records=by_model)
    out.mkdir(mode=0o700)
    (out/"receipt.json").write_text(json.dumps(dict(points=weights(),locks=book),indent=2)+"\n")


def observations(private,lab,raw):
    records,bands = [],[]
    prior = {(r["start"],r["period"],r["station"],r["field"],r["method"]):r
             for r in rows(PRIOR/"stations.csv") if r["location"]=="cdec" and r["method"] in NAMES}
    for day in DAYS:
        t,collection = load(raw,day)
        truth,flags = obs(day,t,private,lab)
        for location in LOCATIONS:
            scores = {m:data[location] for m,data in collection.items()}
            for item in detail(day,scores,truth,flags):
                site = item["station"]
                key = (day,item["period"],site,item["field"],item["method"])
                source = prior[key]
                for col in ("n","supported","strong"):
                    assert source[col]==("" if item[col] is None else str(item[col]))
                if location=="midpoint" or site not in CHANNELS:
                    for col in ("rmse","raw_bias"):
                        assert float(source[col])==item[col]
                    assert source["opposed"]==("" if item["opposed"] is None else str(item["opposed"]))
                if site not in CHANNELS:
                    continue
                records.append(dict(location=location,**item))
                if item["period"]=="all" and item["supported"]:
                    j = list(STATIONS).index(site)
                    k = FIELDS.index(item["field"])
                    y = truth[site][:,k]
                    valid = np.isfinite(y)
                    x = scores[item["method"]][:,j,k]
                    report = resolve(t[valid],y[valid],x[valid],bool(k))
                    bands.append(dict(location=location,start=day,station=site,field=item["field"],
                                      method=item["method"],**report))
    return records,bands


def aggregate(data):
    fixed = [r for r in rows(PRIOR/"pooled.csv") if r["location"]=="cdec" and r["method"] in NAMES]
    with patch.object(grade_transfer,"PERIODS",PERIODS):
        for placement in LOCATIONS:
            group = [r for r in data if r["location"]==placement and r["period"]=="all"]
            for r in grade_transfer.pooled(group):
                yield dict(location=placement,**r)
            for record in fixed:
                if record["station"] in CHANNELS:
                    continue
                yield dict(record,location=placement)


def omitting(scores,bands):
    full = {(r["location"],r["station"],r["start"],r["method"]):r for r in scores
            if r["supported"] and r["field"]=="discharge" and r["period"]=="all"}
    wave = {(r["location"],r["station"],r["start"],r["method"]):r for r in bands
            if r["field"]=="discharge"}
    assert set(full)==set(wave)
    for position in LOCATIONS:
        for site in CHANNELS:
            for period,days in PERIODS.items():
                domain = [d for d in days if (position,site,d,"base") in full]
                for omit in ["all",*domain]:
                    keep = [d for d in domain if d!=omit]
                    if not keep:
                        continue
                    for model in NAMES:
                        ids = [(position,site,d,model) for d in keep]
                        n = sum(full[k]["n"] for k in ids)
                        err = math.sqrt(sum(full[k]["n"]*full[k]["rmse"]**2 for k in ids)/n)
                        mismatch = sum(abs(wave[k]["model_twice_daily"]-wave[k]["measured_twice_daily"])
                                       for k in ids)/len(ids)
                        timing = sum(abs(wave[k]["model_late_hours"])*60. for k in ids)/len(ids)
                        yield dict(location=position,site=site,period=period,omitted=omit,method=model,n=n,
                                   starts=" ".join(keep),rmse=err,phase_min=timing,amplitude=mismatch)



def compare(pooled):
    mapping = {(r["location"],r["period"],r["station"],r["field"],r["method"]):r for r in pooled}
    for key,r in mapping.items():
        if key[1]=="six" or key[2] not in CHANNELS:
            continue
        for other in dict.fromkeys(("midpoint",*NAMES)):
            if other==key[-1]:
                continue
            q = mapping[("midpoint",*key[1:])] if other=="midpoint" else mapping[(*key[:-1],other)]
            assert str(r["n"])==str(q["n"]) and r["starts"]==q["starts"]
            delta = float(r["rmse"])-float(q["rmse"])
            yield dict(location=key[0],period=key[1],site=key[2],field=key[3],method=key[4],
                       compared=other,n=r["n"],error=float(r["rmse"]),other=float(q["rmse"]),
                       difference=delta,percent=100.*delta/float(q["rmse"]))


def geography(pooled):
    for location in LOCATIONS:
        for field in FIELDS:
            methods = ("base","dsm","paired")
            selected = {(r["station"],r["method"]):r for r in pooled if r["location"]==location and
                        r["field"]==field and r["period"]=="later"}
            for m in methods:
                rates = {}
                for station in STATIONS:
                    a,b = selected[station,"coupled"],selected[station,m]
                    assert int(a["n"])==int(b["n"]) and a["starts"]==b["starts"]
                    rates[station] = float(a["rmse"])-float(b["rmse"])
                yield dict(location=location,field=field,control=m,tests=len(rates),
                           wins=sum(d<0. for d in rates.values()),losses=sum(d>0. for d in rates.values()),
                           better=" ".join(s for s,d in rates.items() if d<0.),
                           worse=" ".join(s for s,d in rates.items() if d>0.))


def decision(pooled,omitted):
    score = {(r["location"],r["station"],r["field"],r["method"]):r for r in pooled if r["period"]=="later"}
    tests = {}
    views = defaultdict(list)
    for r in omitted:
        if r["period"]=="later":
            views[r["location"],r["site"],r["omitted"]].append(r)
    for location in LOCATIONS:
        checks = {}
        for station in CHANNELS:
            sample = [k for k in views if k[:2]==(location,station)]
            assert sample and len(sample)>2
            for key in sample:
                readings = {r["method"]:r for r in views[key]}
                assert set(readings)==set(NAMES)
                candidate = readings["coupled"]
                for rival in ("paired","base","dsm"):
                    base = readings[rival]
                    assert base["n"]==candidate["n"] and base["starts"]==candidate["starts"]
                    label = "_".join((station,key[-1],rival))
                    for item in ("rmse","phase_min"):
                        checks[label+"_"+item] = candidate[item]<=base[item]
            for field,metric in (("stage","rmse"),("discharge","opposed")):
                for rival in ("paired","base","dsm"):
                    base = score[location,station,field,rival]
                    candidate = score[location,station,field,"coupled"]
                    checks[station+"_"+rival+"_"+metric] = float(candidate[metric])<=float(base[metric])
        branch = all(v for k,v in checks.items() if k.startswith("SSS_"))
        tests[location] = dict(checks=checks,steamboat=branch,protected=all(checks.values()))
    return dict(details=tests,all_steamboat=all(tests[k]["steamboat"] for k in LOCATIONS[1:]),
                all_protected=all(tests[k]["protected"] for k in LOCATIONS[1:]))


def main(private,lab,raw,out):
    lock(raw,out)
    records,bands = observations(private,lab,raw)
    combined = list(aggregate(records))
    omitted = list(omitting(records,bands))
    summary = decision(combined,omitted)
    for filename,table in (("stations",records),("tides",bands),("pooled",combined),("sensitivity",omitted),
                           ("comparison",list(compare(combined))),("geography",list(geography(combined)))):
        write(out/(filename+".csv"),table)
    (out/"decision.json").write_text(json.dumps(summary,indent=2)+"\n")
    print(summary["all_steamboat"],summary["all_protected"])


if __name__=="__main__":
    main(*(Path(v) for v in sys.argv[1:]))
