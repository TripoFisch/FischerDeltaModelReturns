"""Compare original and new stations on unchanged periods. Keep September separate."""
from pathlib import Path
import csv
import json
import sys

import numpy as np
from fork_grade import score
from fork_project import SITES
from gate_check import inputs,confirm,write
from grade_heads import main as previous
from grade_downstream import records
from get_downstream import parse
from generate_wet import PROOF,CHANNEL,DATES,digest
from wet import OPTIONS

DOWN = PROOF.parent


def data(out,folder,base,meter,modes):
    proof = json.loads((out/"receipt.json").read_bytes())["cases"]
    public = json.loads((DOWN/"signs.json").read_bytes())
    assert all(public["signed_comparison"].values())
    for f,item in public["pages"].items():
        assert digest(folder/f)==item["sha256"]
    for label in DATES.values():
        t,original,old,strong = inputs(base,meter,label)
        confirm(label,original,old,strong)
        observed,_ = parse(json.loads((folder/(label+".json")).read_bytes()),t)
        downstream = out/(label+"-downstream.npz")
        assert digest(downstream)==proof[label]["secondary"]
        with np.load(downstream,allow_pickle=False) as new,np.load(out/(label+".npz"),allow_pickle=False) as prior:
            np.testing.assert_array_equal(new["t"],t)
            for s in ["SUT",*CHANNEL]:
                if s=="SUT":
                    j = list(SITES).index(s)
                    pair = old[s]
                    mask = np.isfinite(pair).all(axis=1)
                    source = prior
                else:
                    j = list(CHANNEL).index(s)
                    pair = np.column_stack([observed[s,k] for k in (20,1)])
                    mask = np.isfinite(pair).all(axis=1) & np.isfinite(observed[s,21])
                    source = new
                series = {m:source[m][:,j] for m in ("base","dsm",*modes)}
                yield label,s,pair,mask,series


def periods(label,s,pair,mask,series):
    for j,k in enumerate(("discharge","stage")):
        detail = score(np.where(mask,pair[:,j],np.nan),{m:a[:,j] for m,a in series.items()},bool(j))
        for period in ("all","week1","week2"):
            subset = detail[period]
            for m,x in subset["models"].items():
                yield dict(start=label,station=s,field=k,method=m,period=period,
                           support=detail["covered"],n=subset["n"],
                           rmse=float(np.sqrt(x["sse"]/subset["n"])),bias=x["bias"])


def later(rows,previous_rows,additional):
    table = []
    for r in rows:
        if r["period"]=="all" and r["support"] and r["station"] in CHANNEL:
            table.append(dict(r,opposed=None))
    for r in previous_rows:
        if r["period"]=="all" and r["valid"]=="True" and r["method"]!="earlier":
            table.append(dict(start=r["start"],station=r["station"],method=r["method"],
                              field="discharge" if r["measure"]=="discharge" else "stage",
                              n=int(r["n"]),rmse=float(r["rmse"]),opposed=int(r["opposed"])))
    for r in additional:
        if r["method"] not in ("earlier","old_observations") and int(r["n"])>=1008:
            table.append(dict(start=r["start"],station="public_"+r["station"],method=r["method"],
                              field=r["field"],n=int(r["n"]),rmse=float(r["rmse"]),opposed=None))
    groups = {}
    for r in table:
        if r["start"]=="sep03":
            continue
        key = tuple(r[k] for k in ("station","field","method"))
        groups.setdefault(key,[]).append(r)
    for (station,k,m),paired in groups.items():
        n = sum(r["n"] for r in paired)
        yield dict(station=station,field=k,method=m,n=n,starts=len(paired),
                   rmse=(sum(r["n"]*r["rmse"]**2 for r in paired)/n)**.5,
                   opposed=sum(r["opposed"] for r in paired) if station in ("SUT","SSS") and k=="discharge" else None)


def verdict(whole,roll,modes):
    tide = {(r["station"],r["method"],r["start"]):r for r in whole if r["quantity"]=="discharge"}
    records = {(r["station"],r["field"],r["method"]):r for r in roll}
    answers = {}
    for m in modes:
        tests = {}
        for s in ("SUT","MIR"):
            for date in ("oct03","nov02"):
                new = tide[s,m,date]
                old = tide[s,"base",date]
                tests[s+"_"+date+"_rmse"] = new["rmse"]<old["rmse"]
                tests[s+"_"+date+"_amplitude"] = (new["m2"]<old["m2"]) if s=="SUT" else (new["m2"]>old["m2"])
            tests[s+"_dsm"] = records[s,"discharge",m]["rmse"] < records[s,"discharge","dsm"]["rmse"]
        tests["strong"] = records["SUT","discharge",m]["opposed"] < records["SUT","discharge","base"]["opposed"]
        for s in ("SSS","RYF","SGG","public_GES"):
            for k in ("discharge","stage"):
                tests[s+"_"+k] = records[s,k,m]["rmse"]<=records[s,k,"base"]["rmse"]
        tests["GES_discharge"] = records["GES","discharge",m]["rmse"]<=records["GES","discharge","base"]["rmse"]
        answers[m] = dict(checks=tests,passes=all(tests.values()))
    return answers


def run(out,folder,public,base,meter,modes=OPTIONS):
    previous(out,public,base,meter,modes)
    (out/"decision.json").rename(out/"earlier_rule.json")
    def series(name):
        with (out/name).open() as f:
            return list(csv.DictReader(f))
    staged = series("starts.csv")
    extra = series("public.csv")
    rows,whole = [],[]
    for label,s,pair,mask,prediction in data(out,folder,base,meter,modes):
        rows.extend(periods(label,s,pair,mask,prediction))
        whole.extend(records(label,s,"site",dict(measured=pair,**prediction),mask,True))
    frozen = {(r["start"],r["station"],r["quantity"],r["method"]):r for r in
              csv.DictReader((DOWN/"quarter_hours.csv").read_text().splitlines()) if r["where"]=="site"}
    for r in whole:
        if r["method"] in modes or r["station"]=="SUT":
            continue
        earlier = frozen.pop((r["start"],r["station"],r["quantity"],r["method"]))
        assert r["n"]==int(earlier["n"])
        for k in ("rmse","sd","m2","late_hours"):
            np.testing.assert_allclose(r[k],float(earlier[k]),atol=1.e-10)
    assert not frozen
    roll = list(later(rows,staged,extra))
    decision = verdict(whole,roll,modes)
    for name,values in (("periods",rows),("response",whole),("later",roll)):
        write(out/(name+".csv"),values)
    (out/"decision.json").write_text(json.dumps(decision,indent=2,allow_nan=False)+"\n")


if __name__=="__main__":
    run(*(Path(p) for p in sys.argv[1:]))
