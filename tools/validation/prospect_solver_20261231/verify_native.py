"""Recompute support, pooled errors, directions and decision gates using public summaries only."""
from pathlib import Path
from math import isclose, sqrt
import csv
import json

HERE = Path(__file__).resolve().parent
DAYS = ("08-19","09-03","10-03","10-18","11-02","11-19")
LATER = DAYS[2:]
DEFAULT = 'split'
NULL = {"upstream":"plain_up","downstream":"plain_down"}


def read(name):
    return json.loads((HERE/name).read_bytes())


def rows(folder,name):
    with (folder/name).open() as f:
        return list(csv.DictReader(f))


def check():
    receipts = read("receipt.json")
    decisions = read("decision.json")
    assert set(receipts)==set(DAYS)
    statuses = {}
    for d,items in receipts.items():
        for m,r in items["details"].items():
            assert r["day"]==d and r["mode"]==m
            statuses[d,m]=r
            if not r["solver"]:
                assert r["failure"] and "projection" not in r
                continue
            assert r["minimum_volume_m3"]>0. and r["projection"]
            if "balances" in r:
                assert min(x["minimum_m3"] for x in r["surfaces"])>0.
                assert r["balances"] == (r["max_link_residual_m3s"]<1.e-4 and
                    r["cumulative_error_fraction"]<1.e-3 and r.get("spur_relative_error",0.)<.001 and
                    max(r["max_head_difference_m"],r["max_opposing_head_m"])<=2.e-4)
    prior = HERE.parent/"prospect_reference_20261231"
    joined = rows(prior,"starts.csv")+rows(HERE,"native.csv")
    data = {(r["start"],r["station"],r["field"],r["method"]):r
            for r in joined if r["period"]=="all" and r["supported"]=="True"}
    summary = {}
    for r in rows(HERE,"pooled.csv"):
        day = r["starts"].split()
        key = (r["station"],r["field"],r["method"])
        group = [data[d,*key] for d in day]
        assert all(d in DAYS for d in day) and len(day)==len(set(day))
        n = sum(int(x["n"]) for x in group)
        assert n==int(r["n"])
        value = sqrt(sum(float(x["rmse"])**2*int(x["n"]) for x in group)/n)
        assert isclose(value,float(r["rmse"]),abs_tol=1.e-10)
        for k in ("strong","opposed"):
            if r[k]:
                assert int(r[k])==sum(int(x[k]) for x in group)
        if r["period"]=="all_later":
            assert set(day)=={d for d in LATER if (d,*key) in data}
            summary[key]=r
    for m,verdict in decisions.items():
        if "checks" not in verdict:
            assert not verdict["passed"] and any(not statuses[d,m]["solver"] or
                   not statuses[d,NULL.get(m,DEFAULT)]["solver"] for d in DAYS)
            continue
        tests = verdict["checks"]
        assert tests["balances"]==all(statuses[d,m]["balances"] for d in DAYS)
        for s in ("SUT","MIR"):
            assert tests[s+"_same_file"]==(float(summary[s,"discharge",m]["rmse"]) <
                                          float(summary[s,"discharge","dsm"]["rmse"]))
        for c in ("base",NULL.get(m,DEFAULT)):
            for s in ("SUT","MIR"):
                for d in LATER:
                    current,prior = (data.get((d,s,"discharge",model)) for model in (m,c))
                    ok = None if not current or not prior else float(current["rmse"])<float(prior["rmse"])
                    assert tests[d+"_"+s+"_"+c] == ok
            assert tests["strong_"+c]==(int(summary["SUT","discharge",m]["opposed"]) <
                                       int(summary["SUT","discharge",c]["opposed"]))
            for s in ("SSS","RYF","SGG","GES"):
                for k in ("stage","discharge"):
                    current,prior = (summary.get((s,k,model)) for model in (m,c))
                    ok = None if not current or not prior else float(current["rmse"])<=float(prior["rmse"])
                    assert tests[s+"_"+k+"_"+c]==ok
        assert verdict["passed"] == all(tests.values())
    print(len(statuses),"registered river solves checked with all submitted summaries.")


if __name__=="__main__":
    check()
