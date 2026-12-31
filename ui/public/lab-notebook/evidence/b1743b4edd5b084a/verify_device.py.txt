"""Check complete support and the registered decision rule, with standard Python only."""
import csv
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
COUNTS = ("steps","wet_steps","dry_changes","iterations","unfinished","pressure_or_sign",
          "opposed","false_stops","failed","oracle_failed","outside_reference")
PEAKS = ("peak_iterations","peak_head_m","peak_law_m3s","peak_reference_m3s")
VOLUMES = ("absolute_law_m3","absolute_reference_m3")
DAYS = ("08-19","09-03","10-03","10-18","11-02","11-19")


def decide():
    section = HERE.parent/"prospect_control_section_20261231"
    proof = json.loads((section/"support.json").read_bytes())
    inputs = {(d,k) for d in DAYS for k in ("crest","fine","very_fine") if proof[d+"-"+k]["complete"]}
    with (HERE/"rates.csv").open() as stream:
        rows = list(csv.DictReader(stream))
    methods = sorted({x["method"] for x in rows})
    assert len(inputs)==17 and len(methods)==8 and len(rows)==17*2*len(methods)
    result = {}
    for m in methods:
        trials = {}
        for spec in ("fixed","responsive"):
            data = [x for x in rows if x["mode"]==spec and x["method"]==m]
            assert {(x["day"],x["host"]) for x in data}==inputs
            for r in data:
                assert int(r["peak_iterations"])<=40
                assert int(r["steps"])==(3984 if r["day"]=="11-19" else 4032)
                assert r["accepted_host"]==str(proof[r["day"]+"-"+r["host"]]["passed"])
                assert 0<=int(r["opposed"])<=int(r["pressure_or_sign"])<=int(r["failed"])
                assert 0<=int(r["false_stops"])<=int(r["failed"])
            count = {k:sum(int(x[k]) for x in data) for k in COUNTS}
            assert count["steps"]==68400
            worst = {k:max(float(x[k]) for x in data) for k in PEAKS}
            error = {k:sum(float(x[k]) for x in data) for k in VOLUMES}
            trials[spec] = dict(**count,**worst,**error)
        eligible = all(all(v[k]==0 for k in ("unfinished","failed","outside_reference","oracle_failed"))
                       for v in trials.values())
        iterations = sum(v["iterations"] for v in trials.values())
        result[m] = dict(tests=trials,eligible=eligible,updates=iterations)
    best = min((m for m in result if result[m]["eligible"]), key=lambda m:result[m]["updates"],default=None)
    return dict(details=result,followup=best)


if __name__=="__main__":
    outcome = decide()
    assert outcome==json.loads((HERE/"summary.json").read_bytes())
    print("Matched every sealed head history and all local acceptance decisions.")
