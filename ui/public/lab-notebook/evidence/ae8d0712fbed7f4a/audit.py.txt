"""Verify inlet timing and recover the six-start comparisons without solver inputs."""
from hashlib import sha256
import json
from pathlib import Path
import sys

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/"canal_banks_seasons_20261231"))
from review import combined,close

STARTS=("aug19","sep03","oct03","oct18","nov02","nov19")


def file(path):
    return json.loads((HERE/path).read_bytes())


def sha(path):
    return sha256((HERE/path).read_bytes()).hexdigest()


def review(result):
    cases=result["starts"]
    summary=result["summary"]
    valid=[key for key in STARTS if cases[key]["eligible"]]
    assert summary["eligible"]==valid
    for row in cases.values():
        assert row["eligible"]==(5*row["paired"]>=4*row["expected"])
        for arm in ("candidate","control"):
            assert row["all_hours"][arm]["samples"]==row["paired"]
    s=[k for k in valid if k in STARTS[:2]]
    f=[k for k in valid if k in STARTS[2:]]
    for group,days in (("eligible_scores",valid),("summer",s),("fall",f),("all_starts",STARTS)):
        for arm in ("control","candidate"):
            close(summary[group][arm],combined([cases[d]["all_hours"][arm] for d in days]))
    starts=sum(cases[k]["all_hours"]["candidate"]["rms"]<cases[k]["all_hours"]["control"]["rms"]
               for k in valid)
    n=sum(cases[k]["blocks"] for k in valid)
    victories=sum(cases[k]["block_wins"] for k in valid)
    assert (summary["starts_won"],summary["blocks"],summary["blocks_won"])==(starts,n,victories)
    passes=None
    if len(valid)>=4 and s and f:
        totals=summary["eligible_scores"]
        passes=(starts>len(valid)/2 and victories>n/2 and
                abs(totals["candidate"]["bias"])<abs(totals["control"]["bias"]) and
                all(summary[g]["candidate"]["rms"]<summary[g]["control"]["rms"]
                    for g in ("eligible_scores","summer","fall")))
    assert summary["passes"]==passes
    return passes


def verify():
    proof=file("proof.json")
    observed=file("scores.json")
    simple=file("simple.json")
    assert observed["seal"]==sha("proof.json") and observed["scorer"]==sha("evidence.py")
    assert simple["code"]==sha("simple.py") and simple["inputs"]["model"]==sha("scores.json")
    assert proof["controls"]==sha("../canal_banks_seasons_20261231/sealed.json")
    assert observed["origin"]==sha("../canal_banks_seasons_20261231/comparison.json")
    for k in STARTS:
        row=proof["products"][k]
        assert row["code"]==sha("inlet.py") and row["operator"]==sha("turnover.py")
        for source in (simple["inputs"],proof["captures"]):
            r=source["records"][k]
            assert r["start"]==row["source"]["issue"]-25*3600 and r["end"]==r["issue"]-3600
        for measurement in row["fields"].values():
            for m in measurement["budgets"].values():
                assert m["relative"]<1.e-9 and m["maximum"]<=1.+1.e-12
                assert m["extra_m3"]==0.
    for label,competitors in observed["results"].items():
        for values in competitors.values():
            outcomes=[review(group) for name,group in values.items() if name.startswith("s")]
            assert len(outcomes)==4
            assert values["passes_all"]==(all(outcomes) if None not in outcomes else None)
    for label,group in simple["results"].items():
        review(group)
        for arm in ("control","candidate"):
            close(group["summary"]["all_starts"][arm],combined([x[arm] for x in group["leads"].values()]))
    print("All inlet comparisons, observation windows and transport checks passed.")


if __name__=="__main__":
    verify()
