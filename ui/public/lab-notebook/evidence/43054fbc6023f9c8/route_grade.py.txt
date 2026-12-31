"""Use exactly the fixed evaluation times and station masks for three inflow substitutes."""
from collections import defaultdict
from pathlib import Path
import json
import sys

import numpy as np

from grade_free import WEEKS,alternatives,rms
from grade_risk import (CONTROL,STATIONS,LOCATIONS,obs,load,scores_at,grouped,write,rows,saved)
from route_replay import CASES,DAYS,INPUT,MATCH,MODES,OPTIONS,RISK,read,digest

HERE = Path(__file__).resolve().parent
NEEDS = ("FPT","SUT","SSS","SDC")


def protected(raw,history,historic,out):
    previous = read(RISK/"receipt.json")["records"]
    verified = read(INPUT/"receipt.json")["inputs"]
    mapped = read(CONTROL/"receipt.json")["locks"]
    locks = {}
    correct = True
    for day in DAYS:
        fixed = previous[day]["base"]["batch"]["original"]
        assert verified[day]["digest"]==digest(historic/(day+".npz"))
        for name in ("base","dsm","paired","coupled"):
            control = history/(day+"-"+name+".npz")
            assert digest(control)==mapped[day]["records"][name]["projection"]
        members = {}
        for mode in MODES:
            title = day+"-"+mode
            r = read(raw/(title+".json"))
            assert r["earlier"]==fixed["prediction"]
            assert r["water"]==CASES[day]["water_sha256"]
            assert r["member"]==mode and r["day"]==day
            members[mode] = r
            if r["completed"]:
                assert digest(raw/(title+".npz"))==r["prediction"]
                assert all(fixed[k]==r[k] for k in MATCH)
                assert r["unchanged"]==members["original"]["unchanged"]
            else:
                assert not r["valid"] and r["failure"]
            correct &= r["valid"] and r["completed"]
        locks[day] = members
    proof = dict(records=locks,eligible=correct,risk=digest(RISK/"receipt.json"),
                 forcing=digest(INPUT/"receipt.json"))
    out.mkdir(mode=0o700)
    (out/"receipt.json").write_text(json.dumps(proof,indent=2,allow_nan=False)+"\n")
    return correct


def response(day,raw,history,historic,truth,locked,screen):
    with np.load(historic/(day+".npz"),allow_pickle=False) as f:
        data = {k:f[k] for k in f.files}
    shortcuts = alternatives(data,"base")
    y = truth["FPT"][:,0]
    _,old = saved(raw,day+"-original")
    j = list(STATIONS).index("FPT")
    base = locked["base"]["midpoint"][:,j,0]
    np.testing.assert_array_equal(base,shortcuts["station"])
    np.testing.assert_array_equal(old["calibration"],shortcuts["location"])
    for mode in OPTIONS:
        _,result = saved(raw,day+"-"+mode)
        np.testing.assert_array_equal(result["t"],data["t"])
        locked[mode] = {k:result[k] for k in LOCATIONS}
        model = result["midpoint"][:,j,0]
        calibration = result["calibration"]
        diff = result["weighted"][2::3]-old["weighted"][2::3]
        mapped = base+diff
        for week,w in WEEKS.items():
            ok = np.isfinite(y[w])
            if not ok.any():
                continue
            measured = y[w][ok]
            def error(q):
                return rms(q[w][ok]-measured)
            immediate = shortcuts["estimate_"+mode]
            assert abs(error(immediate)-screen[day,week,mode])<1.e-8
            yield dict(day=day,week=week,source=mode,n=len(measured),
                       original=error(base),proxy=error(immediate),instant=error(mapped),
                       routed=error(model),control_location=error(old["calibration"]),
                       routed_location=error(calibration),supply_rms=rms(diff[w][ok]),
                       response_rms=rms((model-base)[w][ok]),
                       mismatch_rms=rms((model-mapped)[w][ok]),
                       original_bias=float((base[w][ok]-measured).mean()),
                       routed_bias=float((model[w][ok]-measured).mean()))


def decision(items):
    table = {(r["site"],r["field"],r["period"],r["location"],r["span"],r["omitted"],r["method"]):r
             for r in items}
    summary = {}
    for mode in OPTIONS:
        stops = defaultdict(set)
        changes = {}
        for ident,r in table.items():
            site,field,period,location,span,omitted,method = ident
            if method!=mode:
                continue
            old = table[*ident[:-1],"base"]
            assert old["n"]==r["n"] and old["starts"]==r["starts"]
            winner = span=="later" and field=="discharge" and site in NEEDS
            if r["rmse"]>old["rmse"] or (winner and r["rmse"]==old["rmse"]):
                stops[span+"_"+field].add(site)
            if field=="discharge" and r["opposed"]>old["opposed"]:
                stops[span+"_direction"].add(site)
            if span=="later" and field=="discharge" and period=="all" and location=="USBR" and omitted=="all":
                changes[site] = dict(n=r["n"],dates=r["starts"],change=r["rmse"]-old["rmse"])
        missing = set(NEEDS)-set(changes)
        if missing:
            stops["missing"] = missing
        summary[mode] = dict(changes=changes,eligible=not stops,
                             reasons={k:sorted(v) for k,v in stops.items()})
    return summary

def main(private,lab,history,historic,raw,out):
    if not protected(raw,history,historic,out):
        print("A numerical control failed. Preserve all receipts and do not open target data.")
        return
    fixed = {(r["start"],r["station"],r["location"],r["field"],r["method"],r["period"]):r
             for r in rows(CONTROL/"stations.csv")}
    baseline = {(r["start"],r["station"],r["location"],r["field"],r["method"],r["period"]):r
                for r in rows(RISK/"starts.csv") if r["method"] in ("base","dsm","paired","coupled")}
    screens = {(r["day"],r["week"],r["quantity"].split("_",1)[1]):float(r["rms"])
               for r in rows(INPUT/"starts.csv") if r["method"]=="base" and r["scope"]=="full"
               and r["band"]=="raw" and r["quantity"].startswith("estimate_")}
    scored,location = [],[]
    for day in DAYS:
        t,models = load(history,day)
        truth,flags = obs(day,t,private,lab)
        location.extend(response(day,raw,history,historic,truth,models,screens))
        scored.extend(scores_at(day,t,models,truth,flags,fixed))
    for r in scored:
        if r["method"] not in OPTIONS:
            prior = baseline.pop(tuple(r[k] for k in ("start","station","location","field","method","period")))
            assert int(prior["n"])==r["n"] and r["rmse"]==float(prior["rmse"])
            if r["field"]=="discharge":
                assert int(prior["opposed"])==r["opposed"]
    assert not baseline
    pooled = list(grouped(scored))
    result = decision(pooled)
    for title,items in (("starts",scored),("response",location),("pooled",pooled)):
        write(out/(title+".csv"),items)
    (out/"decision.json").write_text(json.dumps(result,indent=2,allow_nan=False)+"\n")
    print({k:v["eligible"] for k,v in result.items()})


if __name__=="__main__":
    main(*(Path(x) for x in sys.argv[1:]))
