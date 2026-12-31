"""Freeze all completed methods and score the native network on the original public pairs."""
from pathlib import Path
import json
import sys

import numpy as np

from common_grade import assess
from common_water import ATTRIBUTION
from control import DAYS, digest
from gate_check import write
from mapped import OPTIONS, NULL

LATER = ("10-03","10-18","11-02","11-19")


def freeze(reference, source, out, other):
    earlier = json.loads((other/'receipt.json').read_bytes())
    old = json.loads((reference/"receipt.json").read_bytes())
    checks = {(day,code):json.loads((source/(day+"-"+code+".json")).read_bytes())
              for day in DAYS for code in OPTIONS}
    completed = [code for code in OPTIONS if all(checks[day,code]["solver"] for day in DAYS)]
    receipt = {}
    if all(earlier[d]["details"]["tidal"]["solver"] for d in DAYS):
        names = completed+["earlier_native"]
    else:
        names = completed
    for day in DAYS:
        path = reference/(day+".npz")
        assert digest(path) == old[day]["predictions"]
        with np.load(path,allow_pickle=False) as original:
            fields = {k:original[k] for k in ("t",*ATTRIBUTION)}
        for code in completed:
            path = source/(day+"-"+code+".npz")
            assert digest(path) == checks[day,code]["projection"]
            with np.load(path,allow_pickle=False) as data:
                np.testing.assert_array_equal(data["t"],fields["t"])
                fields[code] = data["values"]
                assert fields[code].shape == fields["base"].shape
        baseline = other/(day+".npz")
        assert digest(baseline)==earlier[day]["predictions"]
        if "earlier_native" in names:
            with np.load(baseline,allow_pickle=False) as old_native:
                np.testing.assert_array_equal(old_native["t"],fields["t"])
                fields["earlier_native"] = old_native["tidal"]
        target = out/(day+".npz")
        with target.open("xb") as f:
            np.savez(f,**fields)
        receipt[day] = dict(predictions=digest(target), comparison=old[day]["predictions"],
                            details={m:checks[day,m] for m in OPTIONS})
    with (out/"receipt.json").open("x") as f:
        json.dump(receipt,f,indent=2,allow_nan=False)
        f.write("\n")
    return names, checks


def review(completed, checks, groups, pooled):
    all_days = {(r["start"],r["station"],r["field"],r["method"]):r for r in groups if r["supported"]}
    late = {(r["station"],r["field"],r["method"]):r for r in pooled if r["period"]=="all_later"}
    results = {}
    for m in OPTIONS:
        if m.startswith("plain"):
            continue
        split = NULL.get(m,"plain")
        if m not in completed or split not in completed:
            results[m] = dict(passed=False, reason="Incomplete solve")
            continue
        tests = dict(balances=all(checks[d,m]["balances"] for d in DAYS))
        for s in ("SUT","MIR"):
            tests[s+"_same_file"] = late[s,"discharge",m]["relative_to_dsm"] < 0.
            for d in LATER:
                for method in ("base",split):
                    prior = all_days.get((d,s,"discharge",method))
                    trial = all_days.get((d,s,"discharge",m))
                    tests[d+"_"+s+"_"+method] = None if not prior or not trial else trial["rmse"] < prior["rmse"]
        for method in ("base",split):
            tests["strong_"+method] = late["SUT","discharge",m]["opposed"] < late["SUT","discharge",method]["opposed"]
            for s in ("SSS","RYF","SGG","GES"):
                for k in ("stage","discharge"):
                    prior = late.get((s,k,method))
                    trial = late.get((s,k,m))
                    tests[s+"_"+k+"_"+method] = None if not prior or not trial else trial["rmse"] <= prior["rmse"]
        results[m] = dict(checks=tests,passed=all(tests.values()))
    return results


def main(private, lab, reference, source, out, other):
    out.mkdir(mode=0o700)
    completed, checks = freeze(reference,source,out,other)
    rows, groups, pooled = assess(private,lab,out,methods=(*ATTRIBUTION,*completed))
    verdict = review(completed,checks,groups,pooled)
    write(out/"native.csv",[r for r in rows if r["method"] in completed])
    write(out/"pooled.csv",pooled)
    (out/"decision.json").write_text(json.dumps(verdict,indent=2,allow_nan=False)+"\n")


if __name__ == "__main__":
    main(*(Path(p) for p in sys.argv[1:]))
