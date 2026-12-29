"""Rebuild the matched tables from compact public records in a scratch copy."""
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
ORDERS = ("1", "2", "3")
ARMS = [place+"_"+order for place in ("delay", "canal", "shoal", "joint") for order in ORDERS]


def effects(runs, arm):
    row = runs[arm]
    return {site: v["shift"] for site,v in row["bands"]["whole"].items() if v["n"] >= 24}


def inspect(records, summary):
    baseline = old.read(SUPPLY/"loading-records.json")
    interactions = []
    sides = {}
    shear = {}
    earlier=VAL/"bay_lake_motion_20261229"
    previous=old.read(earlier/"south-records.json")
    for case in old.CASES:
        runs = records[case]
        assert set(runs) == set(["control"]+ARMS)
        ref = runs["control"]
        assert ref==previous[case]["control"]
        assert all(ref[k] == baseline[case]["control"][k] for k in
                   ("base", "water", "observed", "run", "times"))
        for name, run in runs.items():
            assert run["minimum"] >= 0 and run["pool"]["minimum"] >= 0
            b = run["budget"]
            assert b["assimilated"] == 0
            assert abs(b["mass_start"]/ref["budget"]["mass_start"]-1) < 1e-12
            assert abs(b["unaccounted"]/b["mass_start"]) < 1e-6
            assert abs(run["residual"]-abs(b["unaccounted"]/b["mass_start"])) < 1e-14
            if name == "control":
                assert run["audit"] == {}
                continue
            location, order = name.split("_")
            labels = {"cut","west"} if location in ("joint","delay") else set()
            if location!="delay":
                labels.add("shear")
            assert set(run["audit"])==labels
            sides.setdefault(name,{})
            shear.setdefault(name,{})
            for label, audit in run["audit"].items():
                if label=="shear":
                    channels=audit["channels"]
                    assert set(channels)==({"297"} if location=="shoal" else {"205","206","213"})
                    for ident,row in channels.items():
                        assert row["method"]==["tide","memory","turnover"][int(order)-1]
                        assert 0<row["after"]<=row["prior"] and 0<row["gain"]<=1
                        assert row["seconds"]>0 and 0<row["p"]<1
                        assert abs(row["after"]-row["gain"]*row["prior"])<1.e-9
                        shear[name].setdefault(ident,[]).append(row)
                    if location=="joint":
                        assert audit==runs["canal_"+order]["audit"]["shear"]
                    continue
                assert audit["order"]==("mixed" if label=="cut" else "recent")
                pr=audit["pressure"]
                assert pr["law"]==["reach","throat","chain"][int(order)-1]
                assert 0<=pr["opposite"]+pr["tail"]<=1 and pr["seconds"]>0 and pr["gap"]>0
                assert audit["minimum_ec"] >= 0
                assert min(audit["initial_mass"],audit["final_mass"]) >= 0
                assert 0 < audit["new_hours"] < (332 if case=="nov19" else 336)
                assert 0 <= audit["minimum"] <= min(audit["initial"],audit["final"])
                assert max(audit["initial"],audit["final"])<=audit["maximum"]
                assert 0 < audit["released"] and 0 < audit["entered"]
                assert -1e-5 <= audit["prior_release"] <= audit["initial"]+1e-5
                assert abs(audit["initial"]+audit["entered"]-audit["released"]-audit["final"])<1e-4
                assert audit["water_error"]<1e-4
                sides.setdefault(name,{}).setdefault(label,[]).append(audit)
                # Only chemistry may differ in the matching simultaneous replay.
                for prop in ("minimum","maximum","initial","final","entered","released","initial_mass",
                             "pressure","prior_release","new_hours"):
                    assert audit[prop]==runs["delay_"+order]["audit"][label][prop]
        for order in ORDERS:
            name="joint_"+order
            single=[s+"_"+order for s in ("delay","canal")]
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
        for label, rows in sides[name].items():
            amounts=[a["maximum"] for a in rows]
            agevol=[a["released"]-a["prior_release"] for a in rows]
            parts[label]=dict(low=min(amounts),high=max(amounts),
                released=sum(a["released"] for a in rows),
                prior_share=sum(a["prior_release"] for a in rows)/sum(a["released"] for a in rows),
                age_h=sum(a["new_hours"]*v for a,v in zip(rows,agevol,strict=True))/sum(agevol),
                max_gap=max(a["water_error"] for a in rows),
                max_transfer_error=max(a["max_transfer_error"] for a in rows))
            hours=[a["pressure"]["seconds"]/3600 for a in rows]
            parts[label].update(first=min(hours),last=max(hours),
                opposite=mean(a["pressure"]["opposite"] for a in rows),
                tail=mean(a["pressure"]["tail"] for a in rows))
        ratios={}
        for label,rows in shear[name].items():
            ratios[label]=dict(low=min(u["gain"] for u in rows),
                               high=max(u["gain"] for u in rows),
                               first=min(u["seconds"] for u in rows)/3600,
                               last=max(u["seconds"] for u in rows)/3600)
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
        early=records["aug19"][name]["bands"]["d1-2"]["DGL"]
        challenge=[]
        for case,runs in records.items():
            original=previous[case]["different"]["bands"]["whole"]
            for code,y in runs[name]["bands"]["whole"].items():
                v=original[code]
                assert v["n"]==y["n"]
                if v["n"]<24:
                    continue
                assert v["prior"]==y["prior"]
                challenge.append(dict(prior=v["after"],after=y["after"],hold=y["hold"]))
        assert len(challenge)==233
        table[name]=dict(relative=old.aggregate(challenge),shear=ratios,august_dgl=early,pool=pool,inventory=parts,changes=per_case,vetoes=counts,holding=holds,
                         qual_difference_by_site={k:mean(v) for k,v in contrast.items()})
    out={}
    for key in ["joint_"+o for o in ORDERS]:
        points=[x for x in interactions if x["arm"]==key]
        assert len(points)==233
        out[key]=dict(largest=max(points,key=lambda x:abs(x["gap"])),
                      mean_absolute=mean(abs(x["gap"]) for x in points))
    initial=previous["aug19"]["different"]["bands"]["d1-2"]["DGL"]
    assert initial["n"]==table["delay_1"]["august_dgl"]["n"]
    assert initial["prior"]==table["delay_1"]["august_dgl"]["prior"]
    old.store("response",dict(arms=table,interactions=out,previous=initial))


def main():
    assert sys.argv[1:] in (["--assemble"],["--public"])
    old.loads("exchange",ARMS)
    records=old.read(HERE/"exchange-records.json")
    summary=old.read(HERE/"exchange-summary.json")["methods"]
    inspect(records, summary)
    scripts=["pressure_run.py","bank_response.py","proof.py","bench_pressure.py"]
    reports=["exchange-records", "exchange-summary", "response"]
    references=[DRAIN/"review.py", DRAIN/"chemistry.py", SUPPLY/"loading-records.json",
                SUPPLY/"source_tag.py", old.QUAL, old.REG, VAL/"bay_island_return_20261229/island.py",
                VAL/"bay_montezuma_20261229/discovery-route.md", VAL/"bay_sherman_followup_20261229/README.md",
                VAL/"bay_grant_followup_20261229/operations.md",
                VAL/"bay_lake_motion_20261229/reproduce.md", VAL/"bay_lake_motion_20261229/south-records.json",
                VAL/"bay_lake_motion_20261229/motion.py", VAL/"bay_lake_motion_20261229/moving_side.py",
                VAL/"bay_reaches_20261229/analogue.py", VAL/"bay_reaches_20261229/analogue-shape.csv"]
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
