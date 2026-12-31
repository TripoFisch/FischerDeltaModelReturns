"""Reproduce the hydraulic acceptance gates from the archived public summaries."""
from pathlib import Path
import csv
import json
from math import isclose

HERE = Path(__file__).resolve().parent
DAYS = ("08-19","09-03","10-03","10-18","11-02","11-19")
TESTS = ("crest","lower_node","low_lip","high_lip","fine","very_fine")
CONTROLS = ("matched","fine_control","very_fine_control")


def read(p):
    return json.loads(p.read_bytes())


def verify():
    results = read(HERE/"decision.json")
    reference = read(HERE.parent/"prospect_spur_20261231/receipt.json")
    original = HERE.parent/"prospect_overflow_20261231"
    book = read(HERE/"receipt.json")
    assert set(book)==set(DAYS)
    assert set(results["scored"])|set(results["withheld"])==set(TESTS)
    for d in DAYS:
        records = book[d]["details"]
        assert set(records)==set(TESTS+CONTROLS)
        old = read(original/(d+"-crest.json"))
        assert records["crest"]["reproduced"]==old["projection"]
        assert records["crest"]["overflow"]["active"]==old["overflow"]["active"]
        assert records["matched"]["reproduced"]==reference[d]["details"]["mapped"]["projection"]
        for mode,r in records.items():
            assert r["day"]==d and r["mode"]==mode
            if not r["solver"]:
                assert r["failure"]
                continue
            assert r["minimum_volume_m3"]>0.
            precision = 1.e-8 if mode.startswith("very") else 1.e-6 if mode.startswith("fine") else 1.e-4
            assert r["tolerance_m"]==precision
            terms = r["surfaces"]
            residual = sum(s["absolute_residual_m3"] for s in terms)/sum(s["inlet_m3"] for s in terms)
            assert isclose(residual,r["cumulative_error_fraction"])
            accepted = (residual<.001 and r["max_link_residual_m3s"]<1.e-4 and
                        r["spur_relative_error"]<.001 and r["max_head_difference_m"]<=.0002 and
                        r["max_opposing_head_m"]<=.0002)
            if mode in TESTS:
                event = r["overflow"]
                assert 0<=event["submerged"]<=event["active"]<=event["steps"]
                assert event["node"]==(308 if mode=="lower_node" else 307)
                assert isclose(event["crest_m"],2.1336+{"low_lip":-.1,"high_lip":.1}.get(mode,0.))
                assert isclose(event["exchange_m3"],event["inward_m3"]+event["outward_m3"],abs_tol=1.e-8)
                accepted = (accepted and r["law_head_m"]<=.0002 and r["opening_difference_m3s"]<=.0001
                            and r["inactive_max_m3s"]<=.0001 and not event["opposed"])
            assert r["balances"]==accepted
    if results["scored"]:
        with (HERE/"pooled.csv").open() as f:
            later = {(r["station"],r["field"],r["method"]):r for r in csv.DictReader(f)
                     if r["period"]=="all_later"}
        with (HERE/"high.csv").open() as f:
            high = list(csv.DictReader(f))
    for m in TESTS:
        control = m+"_control" if m in ("fine","very_fine") else "matched"
        errors = []
        for d in DAYS:
            for target in (m,control):
                entry = book[d]["details"][target]
                if not entry["solver"] or not entry["balances"]:
                    errors.append(d+" "+target)
        if errors:
            assert results["withheld"][m]==errors and m not in results["scored"]
            continue
        verdict = results["scored"][m]
        checks = verdict["checks"]
        for s in ("MIR","SUT"):
            def pooled(name):
                selection = [x for x in high if x["site"]==s and x["day"] in DAYS[2:] and x["method"]==name]
                return (sum(int(x["n"]) for x in selection),sum(float(x["sse"]) for x in selection))
            n,sse = pooled(m)
            count,loss = pooled(control)
            assert n==count
            assert checks[s+"_high"]==bool(n and sse<loss)
            assert checks[s+"_pooled"]==(float(later[s,"discharge",m]["rmse"])<
                                         float(later[s,"discharge",control]["rmse"]))
        assert verdict["passed"]==all(checks.values())
    print("Verified six original reproductions, six mapped controls and all precision decisions.")


if __name__=="__main__":
    verify()
