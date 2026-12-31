"""Score two fixed operators on identical masks after all 30 model histories are sealed."""
from pathlib import Path
from unittest.mock import patch
import json
import shutil
import sys

import numpy as np

import grade_projection
import grade_transfer
from branch_projection import CHANNELS,DAYS,LOCATIONS,NAMES,read
from common_grade import detail,obs
from common_water import STATIONS
from control import digest
from gate_check import write
from grade_sections import rows
from island_grade import PERIODS
from pressure_terms import resolve
from storage_flow import AXES,DT,METHODS,STUDY,synthetic


def lock(book):
    prior = read(STUDY/"receipt.json")
    proof = prior["locks"]
    assert set(book)==set(DAYS) and set(proof)==set(DAYS)
    sections = set()
    for d in DAYS:
        assert set(book[d])==set(METHODS)
        for m,record in book[d].items():
            source = "dsm" if m=="weighted" else m
            original = proof[d]["records"][source]
            assert record["template"]==original["projection"]
            header = record["intake"]
            assert header["day"]==d and header["method"]==source and header["n"]==proof[d]["n"]
            assert header["previous"]==header["step"]==DT and header["forecast_spacing"]==900
            sections.add(header["geometry"])
            assert set(record["proof"])==set(CHANNELS)
            for code,site in record["proof"].items():
                assert site["closure_max"]<=1.e-8 and site["endpoint_max"]<=1.e-8
                assert site["exact_endpoints"] and 0.<site["surface_min"]<=site["surface_max"]
                assert site["dominated"]==(site["rms_residual"]>site["rms_storage"])
                assert set(site["sites"])==set(LOCATIONS)
                for loc,profile in site["sites"].items():
                    assert profile["x"]==prior["points"][loc][code]
                    assert 0.<profile["w_min"]<=profile["w_max"]<1.
        assert book[d]["dsm"]["intake"]==book[d]["weighted"]["intake"]
    assert len(sections)==1


def seal(raw,out):
    synthetic()
    book = read(raw/"lock.json")
    lock(book)
    for d in DAYS:
        for m in METHODS:
            path = raw/"fields"/(d+"-"+m+".npz")
            assert digest(path)==book[d][m]["prediction"]
    out.mkdir(mode=0o700)
    shutil.copyfile(raw/"lock.json",out/"receipt.json")


def master(raw,day):
    t = None
    series = {}
    for m in METHODS:
        p = raw/"fields"/(day+"-"+m+".npz")
        with np.load(p,allow_pickle=False) as f:
            if t is None:
                t = f["t"]
            np.testing.assert_array_equal(t,f["t"])
            series[m] = {loc:f[loc] for loc in LOCATIONS}
        for location,block in series[m].items():
            assert block.shape==(3,len(t),len(STATIONS),2)
            assert np.isfinite(block).all()
            for k in (1,2):
                np.testing.assert_array_equal(block[k,:,:,1],block[0,:,:,1])
            for j,s in enumerate(STATIONS):
                if s not in CHANNELS:
                    for k in (0,1,2):
                        np.testing.assert_array_equal(block[k,:,j],series[m]["midpoint"][0,:,j])
    return t,series


def observed(private,lab,raw):
    scores,bands = [],[]
    baseline = {(r["location"],r["start"],r["period"],r["method"],r["station"]):r
                for r in rows(STUDY/"stations.csv") if r["field"]=="discharge"}
    for day in DAYS:
        t,records = master(raw,day)
        truth,flags = obs(day,t,private,lab)
        for position in LOCATIONS:
            for j,axis in enumerate(AXES):
                fields = {m:s[position][j] for m,s in records.items()}
                for r in detail(day,fields,truth,flags):
                    site = r["station"]
                    if r["field"]!="discharge":
                        continue
                    if site not in CHANNELS:
                        # Outside the two target channels the same predictions
                        # apply to every axis and position. Retain one full copy.
                        if j or position!="midpoint" or r["period"]!="all":
                            continue
                    else:
                        m = r["method"]
                        original = m if m in NAMES else "dsm"
                        source = baseline[position,day,r["period"],original,site]
                        assert r["n"]==int(source["n"]) and str(r["supported"])==source["supported"]
                        if j==0 and m in NAMES:
                            assert r["rmse"]==float(source["rmse"]) and r["opposed"]==int(source["opposed"])
                        if r["period"]=="all" and r["supported"]:
                            i = list(STATIONS).index(site)
                            y = truth[site][:,0]
                            ok = np.isfinite(y)
                            wave = resolve(t[ok],y[ok],fields[m][ok,i,0],False)
                            bands.append(dict(axis=axis,location=position,start=day,station=site,
                                              field="discharge",method=m,**wave))
                    scores.append(dict(axis=axis,location=position,**r))
    return scores,bands


def pooled(data):
    combined = [r for r in data if r["period"]=="all"]
    with patch.object(grade_transfer,"PERIODS",PERIODS):
        for axis in AXES:
            for pos in LOCATIONS:
                group = [r for r in combined if r["station"] in CHANNELS and
                         r["axis"]==axis and r["location"]==pos]
                for r in grade_transfer.pooled(group):
                    yield dict(axis=axis,location=pos,**r)
        others = [r for r in combined if r["station"] not in CHANNELS]
        for r in grade_transfer.pooled(others):
            yield dict(axis="fixed",location="fixed",**r)


def omissions(records,bands):
    with patch.object(grade_projection,"NAMES",METHODS):
        for axis in AXES:
            data = [r for r in records if r["axis"]==axis and r["station"] in CHANNELS]
            selected = [r for r in bands if r["axis"]==axis]
            for r in grade_projection.omitting(data,selected):
                yield dict(axis=axis,**r)


def domain(table):
    key = {(r["axis"],r["location"],r["period"],r["station"],r["method"]):r for r in table}
    for period in ("prior","later"):
        for axis in AXES:
            for pos in LOCATIONS:
                for m in METHODS:
                    comparisons = [("length","length",m),("dsm",axis,"dsm"),("weighted",axis,"weighted")]
                    for name,other,reference in comparisons:
                        differences = {}
                        for station in STATIONS:
                            a = (axis,pos) if station in CHANNELS else ("fixed","fixed")
                            b = (other,pos) if station in CHANNELS else ("fixed","fixed")
                            x,y = key[*a,period,station,m],key[*b,period,station,reference]
                            assert x["n"]==y["n"] and x["starts"]==y["starts"]
                            differences[station] = x["rmse"]-y["rmse"]
                        better = [s for s,v in differences.items() if v<0.]
                        worse = [s for s,v in differences.items() if v>0.]
                        yield dict(axis=axis,location=pos,period=period,method=m,
                                   control=name,wins=len(better),losses=len(worse),
                                   better=" ".join(better),worse=" ".join(worse),
                                   SSS=differences["SSS"],SUT=differences["SUT"])


def changes(omitted):
    keys = {(r["axis"],r["location"],r["period"],r["site"],r["method"],r["omitted"]):r for r in omitted}
    for k,r in keys.items():
        a,p,period,s,m,d = k
        if a=="length" or period=="six" or (d!="all" and period!="later"):
            continue
        length = keys["length",p,period,s,m,d]
        raw = keys[a,p,period,s,"dsm",d]
        weighted = keys[a,p,period,s,"weighted",d]
        assert all(r["n"]==x["n"] and r["starts"]==x["starts"] for x in (length,raw,weighted))
        yield dict(axis=a,location=p,period=period,station=s,method=m,omitted=d,n=r["n"],
                   rmse=r["rmse"],difference=r["rmse"]-length["rmse"],
                   phase_min=r["phase_min"],timing=r["phase_min"]-length["phase_min"],
                   dsm=r["rmse"]-raw["rmse"],weighted=r["rmse"]-weighted["rmse"])


def decision(table,sensitivity,network,book):
    decisions = {}
    for axis in AXES[1:]:
        tests = {}
        for model in METHODS:
            rows = [r for r in sensitivity if r["axis"]==axis and r["method"]==model]
            def improves(code,field):
                group = [r for r in rows if r["station"]==code]
                assert {r["period"] for r in group}=={"prior","later"}
                assert {r["location"] for r in group}==set(LOCATIONS)
                return all(r[field]<0. if code=="SSS" else r[field]<=0. for r in group)
            selected = {(r["axis"],r["location"],r["station"],r["period"]):r for r in table
                        if r["station"] in CHANNELS and r["period"]!="six" and r["method"]==model}
            signs = all(r["opposed"]<=selected["length",*k[1:]]["opposed"]
                        for k,r in selected.items() if k[0]==axis)
            geography = [r for r in network if r["axis"]==axis and r["method"]==model and
                         r["control"]=="length"]
            protected = len(geography)==2*len(LOCATIONS) and all(r["losses"]==0 for r in geography)
            stable = model in ("dsm","weighted") or all(np.sign(r["dsm"])==np.sign(r["weighted"]) for r in rows)
            mass = all(not book[d][model]["proof"][s]["dominated"] for d in DAYS for s in CHANNELS)
            tests[model] = dict(SSS=improves("SSS","difference"),SSS_phase=improves("SSS","timing"),
                                SUT=improves("SUT","difference"),SUT_phase=improves("SUT","timing"),
                                signs=signs,geography=protected,reference=stable,
                                mass=mass if axis=="volume" else True)
        decisions[axis] = dict(tests=tests,passed=all(all(item.values()) for item in tests.values()))
    return decisions


def main(private,lab,raw,out):
    seal(raw,out)
    scores,bands = observed(private,lab,raw)
    combined = list(pooled(scores))
    omitted = list(omissions(scores,bands))
    geography = list(domain(combined))
    contrast = list(changes(omitted))
    checks = decision(combined,contrast,geography,read(out/"receipt.json"))
    for name,table in (("stations",scores),("tides",bands),("pooled",combined),("omitted",omitted),
                       ("network",geography),("contrast",contrast)):
        write(out/(name+".csv"),table)
    (out/"decision.json").write_text(json.dumps(checks,indent=2)+"\n")
    print({key:v["passed"] for key,v in checks.items()})


if __name__=="__main__":
    main(*(Path(p) for p in sys.argv[1:]))
