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
from bank_wedge import survey
from transfer import select

old.HERE = HERE
old.TARGET = "OBI MDM VCU GLE GLC DGL OH4 CSE EMM ANH PCT SSI".split()
ORDERS = ("1", "2", "3")
ARMS = [place+"_"+order for place in ("pair","wave","delta","banks","transfer") for order in ORDERS]


def inspect(records, summary):
    baseline = old.read(SUPPLY/"loading-records.json")
    interactions = {k:[] for k in ARMS}
    checks = {k:[] for k in ARMS}
    earlier=VAL/"bay_lake_motion_20261229"
    previous=old.read(earlier/"south-records.json")
    previous_pressure=VAL/"bay_lake_pressure_20261229"
    waves=old.read(previous_pressure/"exchange-records.json")
    widths=old.read(previous_pressure/"extra-records.json")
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
            if location=="transfer":
                tablefile=VAL/"bay_reaches_20261229"/(case+"-replacement.csv")
                selected=select(tablefile,tablefile.parent/"analogue-shape.csv",name)
                geometry=run["audit"]["geometry"]["channels"]
                assert set(selected)==set(geometry)
                assert set(run["audit"])==({"banks","geometry"} if order=="3" else {"geometry"})
                if order=="1":
                    assert set(geometry)<=set(runs["transfer_2"]["audit"]["geometry"]["channels"])
                for uid,row in geometry.items():
                    assert all(row[k]==v for k,v in selected[uid].items())
                    assert 0<row["gain"]<=1.+1e-12 and row["extra"]>=0
                    assert abs(row["after"]-row["prior"]-row["extra"])<1.e-8
                    assert abs(row["width"]/row["speed"]-row["seconds"])<1.e-8
                    assert abs(row["variance"]*row["gain"]*row["seconds"]/row["speed"]-row["extra"])<1.e-8
                if order=="3":
                    assert geometry==runs["transfer_2"]["audit"]["geometry"]["channels"]
                    side=run["audit"]["banks"]
                    other=runs["banks_2"]["audit"]["banks"]
                    assert side["water_error"]<1.e-4
                    for prop in ("geometry","initial","final","charged","released","maximum","initial_mass"):
                        assert side[prop]==other[prop]
                    assert set(side["geometry"])==set(geometry)
                    for code,x in run["bands"]["whole"].items():
                        if x["n"]<24:
                            continue
                        a=runs["banks_2"]["bands"]["whole"][code]
                        d=runs["transfer_2"]["bands"]["whole"][code]
                        assert x["n"]==a["n"]==d["n"]
                        interactions[name].append(dict(case=case,site=code,
                                  gap=x["shift"]-a["shift"]-d["shift"]))
                        checks[name].append(dict(a=a["after"],b=d["after"],joint=x["after"]))
                continue
            if location=="banks":
                assert set(run["audit"])=={"banks"}
                banks=run["audit"]["banks"]
                assert banks["cells"]>=len(banks["geometry"])>0
                assert banks["geometry"]==survey(VAL/"bay_reaches_20261229"/(case+"-replacement.csv"),name)
                assert banks["water_error"]<1.e-4 and banks["transfer_error"]>=0
                assert min(banks["initial_mass"],banks["final_mass"])>=0
                assert abs(banks["charged"]+banks["initial"]-banks["final"]-banks["released"])<1.e-4
                continue
            assert set(run["audit"])=={"cut","west","geometry"}
            donor=widths[case][("width","spacing","period")[int(order)-1]]
            pressure=previous[case]["different"] if location=="pair" else waves[case]["delay_"+order]
            for label in ("cut","west"):
                a=run["audit"][label]
                assert a["water_error"]<1.e-4 and a["minimum_ec"]>=0
                assert a["released"]>0 and a["entered"]>0
                assert min(a["initial_mass"],a["final_mass"])>=0
                for key in ("order","initial","final","initial_mass","maximum","minimum","entered",
                            "released","prior_release","new_hours"):
                    assert a[key]==pressure["audit"][label][key]
                if location!="pair":
                    assert a["pressure"]==pressure["audit"][label]["pressure"]
            geometry=run["audit"]["geometry"]["channels"]
            assert set(geometry)==({"205","206","213","297"} if location=="delta" else {"205","206","213"})
            for uid,payload in donor["audit"]["width"]["channels"].items():
                for key,val in payload.items():
                    assert geometry[uid][key]==val, (uid,key,geometry[uid][key],val)
            if location=="delta":
                donor=waves[case]["shoal_"+order]
                assert geometry["297"]==donor["audit"]["shear"]["channels"]["297"]
                pressure=runs["wave_"+order]
            for code,x in run["bands"]["whole"].items():
                if x["n"]<24:
                    continue
                a=pressure["bands"]["whole"][code]
                d=donor["bands"]["whole"][code]
                assert x["n"]==a["n"]==d["n"] and x["prior"]==a["prior"]==d["prior"]
                gap=x["shift"]-a["shift"]-d["shift"]
                interactions[name].append(dict(case=case,site=code,gap=gap))
                checks[name].append(dict(a=a["after"],b=d["after"],joint=x["after"]))
    table={}
    out={}
    for name in ARMS:
        r=summary[name]
        assert r["cases"]==old.CASES and not r["unsupported_aligned"]
        a=r["bands"]["whole"]["all"]
        assert a["periods"]==233 and a["reference_n"]==231
        assert r["aligned"]["whole"]["periods"]==21
        extra={}
        if name.startswith("transfer"):
            groups=[runs[name]["audit"]["geometry"]["channels"] for runs in records.values()]
            extra["counts"]=[len(x) for x in groups]
            extra["maxima"]=[max(y["extra"] for y in x.values()) for x in groups]
            extra["common"]=len(set.intersection(*(set(x) for x in groups)))
            extra["union"]=len(set.union(*(set(x) for x in groups)))
        if name.startswith("banks"):
            rows=[runs[name]["audit"]["banks"] for runs in records.values()]
            for prop in ("cells","maximum","released","water_error","transfer_error"):
                extra[prop]=[x[prop] for x in rows]
            sets=[set(x["geometry"]) for x in rows]
            extra["counts"]=[len(x) for x in sets]
            extra["union"]=len(set.union(*sets))
            extra["common"]=len(set.intersection(*sets))
        if checks[name]:
            assert len(checks[name])==233
            for component in ("a","b"):
                rows=checks[name]
                extra[component]=dict(prior=mean(x[component] for x in rows),
                    lower=sum(x["joint"]<x[component] for x in rows),
                    worse5=sum(x["joint"]>1.05*x[component] for x in rows))
            points=interactions[name]
            out[name]=dict(largest=max(points,key=lambda x:abs(x["gap"])),
                           mean_absolute=mean(abs(x["gap"]) for x in points))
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
        table[name]=dict(relative=old.aggregate(challenge),additional=extra,august_dgl=early,pool=pool,changes=per_case,vetoes=counts,holding=holds,
                         qual_difference_by_site={k:mean(v) for k,v in contrast.items()})
    initial=previous["aug19"]["different"]["bands"]["d1-2"]["DGL"]
    assert initial["n"]==table["wave_1"]["august_dgl"]["n"]
    assert initial["prior"]==table["wave_1"]["august_dgl"]["prior"]
    old.store("response",dict(arms=table,interactions=out,previous=initial))


def main():
    assert sys.argv[1:] in (["--assemble"],["--public"])
    old.loads("exchange",ARMS)
    records=old.read(HERE/"exchange-records.json")
    summary=old.read(HERE/"exchange-summary.json")["methods"]
    inspect(records, summary)
    scripts=["pairing.py","bank_wedge.py","check_banks.py","bench.py","transfer.py"]
    reports=["exchange-records", "exchange-summary", "response"]
    references=[DRAIN/"review.py", DRAIN/"chemistry.py", SUPPLY/"loading-records.json",
                SUPPLY/"source_tag.py", old.QUAL, old.REG, VAL/"bay_island_return_20261229/island.py",
                VAL/"bay_montezuma_20261229/discovery-route.md", VAL/"bay_sherman_followup_20261229/README.md",
                VAL/"bay_grant_followup_20261229/operations.md",
                VAL/"bay_lake_motion_20261229/reproduce.md", VAL/"bay_lake_motion_20261229/south-records.json",
                VAL/"bay_lake_motion_20261229/motion.py", VAL/"bay_lake_motion_20261229/moving_side.py",
                VAL/"bay_reaches_20261229/analogue.py", VAL/"bay_reaches_20261229/analogue-shape.csv"]
    references.extend(VAL/"bay_reaches_20261229"/(c+"-replacement.csv") for c in old.CASES)
    references.extend(VAL/path for path in (
        "bay_reaches_20261229/replacement.py","bay_lake_motion_20261229/south.py",
        "bay_lake_pressure_20261229/bank_response.py","bay_lake_pressure_20261229/width_case.py",
        "bay_lake_pressure_20261229/exchange-records.json","bay_lake_pressure_20261229/extra-records.json",
        "bay_lake_pressure_20261229/reproduce.md"))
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
