"""Rebuild the matched tables from compact public records in a scratch copy."""
import json
import os
from pathlib import Path
from statistics import mean
import sys

HERE = Path(__file__).resolve().parent
VAL = Path(os.environ.get("VAL", HERE.parent)).resolve()
DRAIN = VAL / "bay_drain_history_20261229"
SUPPLY = VAL / "bay_supply_origin_20261229"
sys.path.insert(0, str(DRAIN))
import review as old

old.HERE = HERE
old.TARGET = "OBI MDM VCU GLE GLC DGL OH4 CSE EMM ANH PCT SSI".split()
ARMS = "wide narrow ribbon willow fingers blind cut half pocket network sealed day".split()


def effects(runs, arm):
    row = runs[arm]
    return {site: v["shift"] for site,v in row["bands"]["whole"].items() if v["n"] >= 24}


def inspect(records, summary):
    baseline = old.read(SUPPLY/"loading-records.json")
    interactions = []
    sides = {}
    for case in old.CASES:
        runs = records[case]
        assert set(runs) == set(["control"]+ARMS)
        ref = runs["control"]
        assert all(ref[k] == baseline[case]["control"][k] for k in
                   ("base", "water", "observed", "run", "times"))
        for name, run in runs.items():
            assert run["minimum"] >= 0 and run["pool"]["minimum"] >= 0
            b = run["budget"]
            assert b["assimilated"] == 0
            assert abs(b["mass_start"]/ref["budget"]["mass_start"]-1) < 1e-12
            assert abs(b["unaccounted"]/b["mass_start"]) < 1e-6
            assert abs(run["residual"]-abs(b["unaccounted"]/b["mass_start"])) < 1e-14
            for label, audit in run["audit"].items():
                assert audit["steps"] == (3984 if case=="nov19" else 4032)
                assert 0 < audit["amount"] < audit["pre_min"]
                assert audit["minimum_active"] > 0 and audit["water_step_error"] < 1e-7
                assert audit["initial"] >= 0 and audit["final"] >= 0
                assert abs(audit["initial_mass"]-audit["amount"]*audit["initial"]) < .0001
                assert abs(audit["final_mass"]-audit["amount"]*audit["final"]) < .0001
                if audit["mode"] == "none":
                    assert audit["exchange"] == 0 and audit["initial_mass"] == audit["final_mass"]
                elif audit["mode"] == "day":
                    expected = audit["steps"]*300/90000
                    assert abs(audit["exchange"]/audit["amount"]-expected) < 1e-8
                else:
                    assert audit["mode"] == "prism" and audit["exchange"] > 0
                sides.setdefault(name,{}).setdefault(label,[]).append(audit["amount"])
        for name, single in (("network", ("narrow","fingers","cut")), ("sealed", ("ribbon","blind","pocket"))):
            shifts = effects(runs,name)
            coupled = [effects(runs,arm) for arm in single]
            for k in shifts:
                delta = shifts[k]-sum(x[k] for x in coupled)
                interactions.append(dict(case=case,arm=name,site=k,gap=delta))
    table={}
    for name in ARMS:
        r = summary[name]
        assert r["cases"] == old.CASES and not r["unsupported_aligned"]
        a = r["bands"]["whole"]["all"]
        assert a["periods"] == 233 and a["reference_n"] == 231
        assert r["aligned"]["whole"]["periods"] == 21
        parts={}
        for label, amounts in sides[name].items():
            parts[label]=dict(low=min(amounts),high=max(amounts))
        pool = {}
        for k in ("mean","combined"):
            d = [runs[name]["pool"][k]-runs["control"]["pool"]["mean"] for runs in records.values()]
            pool[k]=dict(mean=mean(d),minimum=min(d),maximum=max(d))
        per_case = {}
        for case in old.CASES:
            scored = [item for item in records[case][name]["bands"]["whole"].values() if item["n"]>=24]
            per_case[case] = mean(x["after"]-x["prior"] for x in scored)
        held_rows = [x for starts in records.values()
                     for x in starts[name]["bands"]["whole"].values()
                     if x["n"]>=24 and x["hold"] is not None]
        assert len(held_rows)==231
        holds = old.aggregate(held_rows)
        counts = {band:sum(x["band"]==band for x in r["losses"]) for band in r["bands"]}
        paired = [v for v in r["aligned_rows"] if v["band"]=="whole"]
        contrast = {v["site"]:[] for v in paired}
        for v in paired:
            contrast[v["site"]].append(v["after"]-v["hold"])
        table[name]=dict(pool=pool,inventory=parts,changes=per_case,vetoes=counts,holding=holds,
                         qual_difference_by_site={k:mean(v) for k,v in contrast.items()})
    out={}
    for key in ("network","sealed"):
        points=[x for x in interactions if x["arm"]==key]
        assert len(points)==233
        out[key]=dict(largest=max(points,key=lambda x:abs(x["gap"])),
                      mean_absolute=mean(abs(x["gap"]) for x in points))
    old.store("response",dict(arms=table,interactions=out))


def main():
    assert sys.argv[1:] in (["--assemble"],["--public"])
    old.loads("exchange",ARMS)
    records=old.read(HERE/"exchange-records.json")
    summary=old.read(HERE/"exchange-summary.json")["methods"]
    inspect(records, summary)
    scripts=["trial.py","lake_side.py","recheck.py"]
    reports=["exchange-records", "exchange-summary", "response"]
    references=[DRAIN/"review.py", DRAIN/"chemistry.py", SUPPLY/"loading-records.json",
                SUPPLY/"source_tag.py", old.QUAL, old.REG, VAL/"bay_island_return_20261229/island.py",
                VAL/"bay_montezuma_20261229/discovery-route.md", VAL/"bay_sherman_followup_20261229/README.md",
                VAL/"bay_grant_followup_20261229/operations.md"]
    result=dict(scripts={s:old.receipt(HERE/s) for s in scripts},
                results={k:old.receipt(HERE/(k+".json")) for k in reports},
                inputs={p.resolve().relative_to(VAL).as_posix():old.receipt(p) for p in references})
    if sys.argv[1]=="--assemble":
        old.store("receipts",result)
    else:
        assert old.read(HERE/"receipts.json")==result
        print("public rebuild matched",len(scripts),len(reports),len(references))


if __name__ == "__main__":
    main()
