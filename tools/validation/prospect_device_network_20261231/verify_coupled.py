"""Check storage, local residuals, no-change controls and station decisions from summaries."""
from pathlib import Path
from math import isclose
import csv
import json

from device_run import CONTROLS,METHODS

HERE = Path(__file__).resolve().parent
DAYS = ("08-19","09-03","10-03","10-18","11-02","11-19")


def read(path):
    return json.loads(path.read_bytes())


def verify():
    old = read(HERE.parent/"prospect_gate_check_20261231"/"receipt.json")
    builds = {m:read(HERE/(m+".json")) for m in ("diagnostic","baseline")}
    assert builds["baseline"]["sources"]==builds["diagnostic"]["sources"]
    data = read(HERE/"receipt.json")
    verdict = read(HERE/"decision.json")
    for day in DAYS:
        book = data[day]["details"]
        assert set(book)==set(CONTROLS)|set(METHODS)
        for mode,record in book.items():
            assert record["day"]==day and record["mode"]==mode
            assert record["cpu_s"]>0. and record["wall_s"]>0.
            assert record["tolerance_m"]==.0001
            build = "baseline" if mode.startswith("baseline_") else "diagnostic"
            assert record["binary"]==builds[build]["binary"]
            if mode in CONTROLS:
                reference = old[day]["details"][CONTROLS[mode]]
                assert record["solver"] and reference["balances"]==record["balances"]
                assert record["reproduced"]==reference["projection"]==record["projection"]
            if not record["solver"]:
                assert mode in METHODS and record["failure"]
                continue
            terms = record["surfaces"]
            assert all(p["minimum_m3"]>0 for p in terms) and record["minimum_m3"]>0.
            area = sum(p["absolute_residual_m3"] for p in terms)/sum(p["inlet_m3"] for p in terms)
            assert isclose(area,record["cumulative_error_fraction"])
            valid = (area<.001 and record["max_link_residual_m3s"]<.0001 and
                     record["max_head_difference_m"]<=.0002 and record["max_opposing_head_m"]<=.0002
                     and record["spur_relative_error"]<.001)
            if "overflow" in record:
                event = record["overflow"]
                assert event["node"]==307 and isclose(event["crest_m"],2.1336)
                assert event["steps"]==(3984 if day=="11-19" else 4032)
                assert isclose(event["exchange_m3"],event["inward_m3"]+event["outward_m3"],abs_tol=1.e-7)
                valid = (valid and record["law_head_m"]<=.0002 and record["opening_difference_m3s"]<=.0001
                         and record["inactive_max_m3s"]<=.0001 and not event["opposed"])
                if mode in METHODS:
                    valid = valid and record["peak_law_m3s"]<=1.e-7
            assert valid==record["balances"]
    if verdict["scored"]:
        with (HERE/"pooled.csv").open() as stream:
            later = {(r["station"],r["field"],r["method"]):r for r in csv.DictReader(stream)
                     if r["period"]=="all_later"}
        with (HERE/"high.csv").open() as stream:
            high = list(csv.DictReader(stream))
    for m in METHODS:
        rejected = [d for d in DAYS if not data[d]["details"][m].get("balances",False)]
        if rejected:
            assert rejected==verdict["withheld"][m] and m not in verdict["scored"]
            continue
        decision = verdict["scored"][m]
        checks = decision["checks"]
        for site in ("MIR","SUT"):
            def sum_errors(method):
                rows = [r for r in high if r["site"]==site and r["method"]==method and r["day"] in DAYS[2:]]
                return sum(int(r["n"]) for r in rows),sum(float(r["sse"]) for r in rows)
            n,sse = sum_errors(m)
            count,base = sum_errors("mapped")
            assert n==count and checks[site+"_high"]==bool(n and sse<base)
            trial = float(later[site,"discharge",m]["rmse"])
            for test,comparison in (("pooled","mapped"),("same_file","dsm")):
                assert checks[site+"_"+test]==(trial<float(later[site,"discharge",comparison]["rmse"]))
        assert decision["passed"]==all(checks.values())
    print("Checked 18 exact reproductions, 18 private interventions and every high-water decision.")


if __name__=="__main__":
    verify()
