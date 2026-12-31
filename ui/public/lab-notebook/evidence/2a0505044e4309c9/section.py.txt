"""Compare the pool gate and native 2D critical section on identical supplied head pairs."""
import json
from pathlib import Path
import sys

import numpy as np
from overflow import ideal,CREST,LENGTH,G
from control import DAYS,digest,CASES
from gate_check import write


def compare(a,b):
    gate,free,x,y,_ = ideal(a,b,CREST)
    drowned = y>2.*x/3.
    alternative = np.where(drowned,np.sign(a-b)*LENGTH*y*np.sqrt(2.*G*(x-y)),free)
    assert np.all(abs(alternative)+1.e-9>=abs(gate)) and np.all(abs(alternative)<=abs(free)+1.e-9)
    return gate,alternative,free,x,y,drowned


def sum_flows(records):
    gate,critical,free,top,lower,submerged = compare(records["river"],records["wetland"])
    assert np.isfinite(gate+critical+free).all()
    for name,selection in (("all",slice(None)),("first",slice(0,2016)),("last",slice(2016,None))):
        row = dict(period=name,steps=len(gate[selection]),active=int((top[selection]>0).sum()),
                   wet_low=int((lower[selection]>0).sum()),critical_drowned=int(submerged[selection].sum()))
        for k,m in (("gate",gate),("critical",critical),("free",free)):
            row[k+"_in"] = float(np.maximum(m[selection],0.).sum()*300.)
            row[k+"_out"] = float(np.maximum(-m[selection],0.).sum()*300.)
            row[k+"_submerged"] = float(np.sum(abs(m[selection][lower[selection]>0.]))*300.)
        yield row


def main(raw,out):
    support = {}
    rows = []
    for method in ("crest","fine","very_fine"):
        flags = []
        for d in DAYS:
            key = d+"-"+method
            meta = raw/(key+".json")
            proof = json.loads(meta.read_bytes())
            support[key] = dict(audit=digest(meta),complete=proof["solver"],passed=proof.get("balances",False))
            flags.append(support[key]["passed"])
            if not proof["solver"]:
                continue
            path = raw/(key+"-heads.npz")
            assert digest(path)==path.with_suffix(".sha256").read_text().strip()
            support[key]["sha256"] = digest(path)
            with np.load(path,allow_pickle=False) as data:
                np.testing.assert_array_equal(data["t"],np.arange(CASES[d]["issue"]+300,CASES[d]["last"]+1,300))
                for row in sum_flows(data):
                    if row["period"]=="all":
                        o = proof["overflow"]
                        np.testing.assert_allclose(row["free_in"]+row["free_out"],o["frozen_free_index_m3"])
                        np.testing.assert_allclose(row["gate_out"],o["reversed_index_m3"])
                        assert row["active"]==o["active"] and row["wet_low"]==o["submerged"]
                    rows.append(dict(method=method,day=d,audit_pass=proof["balances"],**row))
        pool = [x for x in rows if x["period"]=="all" and x["method"]==method and x["day"] in DAYS[2:]]
        metrics = dict(eligible=all(flags),later_count=len(pool))
        for key in ("gate","critical","free"):
            metrics[key] = sum(x[key+"_in"]+x[key+"_out"] for x in pool)
            metrics[key+"_submerged"] = sum(x[key+"_submerged"] for x in pool)
        verdict = None
        if all(flags) and metrics["gate"]>0:
            verdict = bool(metrics["critical"]>=1.01*metrics["gate"] or (metrics["gate_submerged"]>0
                            and metrics["critical_submerged"]>=1.05*metrics["gate_submerged"]))
        support[method] = dict(**metrics,followup=verdict)
    out.mkdir(mode=0o700)
    write(out/"signals.csv",rows)
    (out/"support.json").write_text(json.dumps(support,indent=2,allow_nan=False)+"\n")


if __name__=="__main__":
    main(*(Path(p) for p in sys.argv[1:]))
