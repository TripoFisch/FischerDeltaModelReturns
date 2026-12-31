"""Confirm cutoff, pressure-law bounds, volume sums and the followup threshold."""
from pathlib import Path
import csv
import json
import math

HERE = Path(__file__).resolve().parent
DAYS = ("08-19","09-03","10-03","10-18","11-02","11-19")


def check():
    data = json.loads((HERE/"support.json").read_bytes())
    audit = json.loads((HERE.parent/"prospect_gate_check_20261231/receipt.json").read_bytes())
    with (HERE/"signals.csv").open() as f:
        records = list(csv.DictReader(f))
    for m in ("crest","fine","very_fine"):
        valid = True
        totals = {k:0. for k in ("gate","critical","free","gate_submerged","critical_submerged","free_submerged")}
        for d in DAYS:
            entry = data[d+"-"+m]
            control = audit[d]["details"][m]
            assert entry["passed"]==control.get("balances",False)
            valid &= entry["passed"]
            table = {r["period"]:r for r in records if r["method"]==m and r["day"]==d}
            if not entry["complete"]:
                assert not table
                continue
            a,b,c = [table[k] for k in ("all","first","last")]
            assert int(a["steps"])==(3984 if d=="11-19" else 4032)
            for field in ("active","wet_low","critical_drowned","steps"):
                assert int(a[field])==int(b[field])+int(c[field])
            for note in ("_in","_out","_submerged"):
                x,y,z = [float(a[l+note]) for l in ("gate","critical","free")]
                assert x<=y+1.e-6 and y<=z+1.e-6
                for k in ("gate","critical","free"):
                    assert math.isclose(float(a[k+note]),float(b[k+note])+float(c[k+note]),abs_tol=1.e-6)
                    if d in DAYS[2:]:
                        totals[k if note!="_submerged" else k+note]+=float(a[k+note])
        verdict = data[m]
        assert verdict["eligible"]==valid
        for k,v in totals.items():
            assert math.isclose(verdict[k],v,abs_tol=1.e-5)
        expected = None
        if valid and totals["gate"]>0:
            expected = totals["critical"]>=1.01*totals["gate"] or (totals["gate_submerged"]>0 and
                       totals["critical_submerged"]>=1.05*totals["gate_submerged"])
        assert verdict["followup"]==expected
    print(len(records),"week and event indices reproduced.")


if __name__=="__main__":
    check()
