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
from eligible import inventory, select, FRONT, ARMS as ALL

old.HERE = HERE
old.TARGET = "OBI MDM VCU GLE GLC DGL OH4 CSE EMM ANH PCT SSI MAL NSL".split()
ARMS = ALL[1:]
PREVIOUS=VAL/"bay_lake_banks_20261229"


def compare(runs,old_runs):
    pairs=[]
    for c,data in runs.items():
        base=old_runs[c]["bands"]["whole"]
        for s,row in data["bands"]["whole"].items():
            assert row["n"]==base[s]["n"]
            if row["n"]>=24:
                assert row["prior"]==base[s]["prior"]
                pairs.append(dict(row,prior=base[s]["after"]))
    assert len(pairs)==233
    return old.aggregate(pairs)


def inspect(records, summary, surveys):
    baseline=old.read(PREVIOUS/"exchange-records.json")
    lengths=old.read(PREVIOUS/"distance-records.json")
    prior=old.read(VAL/"bay_lake_pressure_20261229"/"exchange-records.json")
    regions={}
    for case in old.CASES:
        runs=records[case]
        assert set(runs)==set(ALL)
        ref=runs["control"]
        assert ref==baseline[case]["control"]==lengths[case]["control"]
        rows,_=inventory(case,VAL)
        cat=surveys[case]
        expected=set(select(rows,{},"scale_2"))|set(select(rows,{},"scale_3"))|{205}
        assert set(map(int,cat))==expected
        ids=select(rows,cat,"surface_2")
        assert set(map(str,ids))==set(lengths[case]["trapped"]["audit"]["banks"]["geometry"])
        for code,item in cat.items():
            assert item["used"]>0 and item["sections"]>=item["used"]
            assert item["high"]>item["low"]>0 and 0<=item["least"]<=item["median"]
            assert item["median"]<=item["high"]-item["low"]+1.e-5
            assert 0<=item["terminal"]<=1+1.e-9 and len(item["checksum"])==64
            assert abs(item["coarse"]-item["median"])<=item["maximum_gap"]+1.e-6
            z0,z1,w0,w1=item["section_medians"]
            assert z0<=z1 and min(w0,w1)>0
            if code!="205":
                assert abs(item["low"]-rows[int(code)]["low"])<1.e-6
                assert item["sections"]==item["used"]
        first=select(rows,cat,"volume_1")[0]
        rest=select(rows,cat,"volume_2")
        assert sorted([first]+rest)==ids
        half=select(rows,cat,"volume_3")
        maximum=sum(cat[str(j)]["median"] for j in ids)
        share=sum(cat[str(j)]["median"] for j in half)/maximum
        assert .5<=share<=1.+1.e-12
        regions[case]=dict(leader=first,leading_share=cat[str(first)]["median"]/maximum,
                           leading_high=cat[str(first)]["median"],all_high=maximum,
                           included=len(ids),half=len(half),fraction=share,
                           grid_gap=max(x["maximum_gap"] for x in cat.values()),
                           summed_high_gap=sum(abs(cat[str(j)]["coarse"]-cat[str(j)]["median"]) for j in ids)/maximum,
                           width_low=cat["205"]["section_medians"][2],
                           width_high=cat["205"]["section_medians"][3])
        for name,run in runs.items():
            assert run["minimum"]>=0 and run["pool"]["minimum"]>=0
            b=run["budget"]
            assert b["assimilated"]==0
            assert abs(b["mass_start"]/ref["budget"]["mass_start"]-1.)<1e-12
            assert abs(b["unaccounted"]/b["mass_start"])<1e-6
            assert abs(run["residual"]-abs(b["unaccounted"]/b["mass_start"]))<1.e-14
            if name=="control":
                assert run["audit"]=={}
                continue
            chosen=select(rows,cat,name)
            audit=run["audit"]
            if not chosen:
                assert not audit and run["run"]==ref["run"]
                continue
            side=audit["banks"]
            assert side["channels"]==chosen
            assert side["water_error"]<.0001 and side["cells"]>=len(chosen)
            assert min(side["initial_mass"],side["final_mass"])>=0
            assert abs(side["initial"]+side["charged"]-side["released"]-side["final"])<.0001
            if name.startswith(("lagoon","link")):
                assert set(audit)=={"banks","cut","west","geometry"}
                law="delta_1" if name=="link_3" else "wave_1"
                donor=baseline[case][law]["audit"]
                assert audit["geometry"]==donor["geometry"]
                for k in ("initial","final","charged","released","maximum","initial_mass"):
                    assert side[k]==runs["surface_2"]["audit"]["banks"][k]
                front=FRONT[int(name[-1])-1] if name.startswith("lagoon") else .3722
                assert audit["west"]["pressure"]["front_fraction"]==front
                for k in ("cut","west"):
                    a=audit[k]
                    assert a["water_error"]<1.e-4 and a["minimum_ec"]>=0
                    assert a["pressure"]["seconds"]==donor[k]["pressure"]["seconds"]
                    if (k=="cut" and name.startswith("lagoon")) or (k=="west" and front==.3722):
                        for p in ("initial","maximum","final","entered","released"):
                            assert a[p]==donor[k][p]
            else:
                assert set(audit)=={"banks"}
    out={}
    for trial,a,d in [("surface_2","volume_1","volume_2"),
                      ("lagoon_2","surface_2","wave_1"),
                      ("link_3","link_1","shoal_1")]:
        gaps=[]
        for c,states in records.items():
            donor=baseline[c] if d=="wave_1" else prior[c] if d=="shoal_1" else states
            for code,x in states[trial]["bands"]["whole"].items():
                if x["n"]<24:
                    continue
                one=states[a]["bands"]["whole"][code]
                two=donor[d]["bands"]["whole"][code]
                assert x["n"]==one["n"]==two["n"]
                gaps.append(dict(case=c,site=code,gap=x["shift"]-one["shift"]-two["shift"]))
        assert len(gaps)==233
        out[trial]=dict(largest=max(gaps,key=lambda z:abs(z["gap"])),mean=mean(abs(z["gap"]) for z in gaps))
    table={}
    for name in ARMS:
        r=summary[name]
        assert r["cases"]==old.CASES and not r["unsupported_aligned"]
        a=r["bands"]["whole"]["all"]
        assert a["periods"]==233 and a["reference_n"]==231 and r["aligned"]["whole"]["periods"]==21
        samples={k:block[name] for k,block in records.items()}
        sides=[z["audit"].get("banks",{}) for z in samples.values()]
        extra=dict(counts=[len(z.get("channels",[])) for z in sides],
                   maxima=[z.get("maximum",0.) for z in sides],
                   relative_surface=compare(samples,{k:z["surface_2"] for k,z in records.items()}))
        if name.startswith(("lagoon","link")):
            law="delta_1" if name=="link_3" else "wave_1"
            extra.update(local=compare(samples,{k:z[law] for k,z in baseline.items()}),
                         central=compare(samples,{k:z["lagoon_2"] for k,z in records.items()}),
                         cut=[z["audit"]["cut"]["maximum"] for z in samples.values()],
                         west=[z["audit"]["west"]["maximum"] for z in samples.values()])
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
        challenge=compare(samples,{k:z["trapped"] for k,z in lengths.items()})
        table[name]=dict(relative=challenge,additional=extra,august_dgl=early,pool=pool,changes=per_case,
                         vetoes=counts,holding=holds,qual_difference_by_site={k:mean(v) for k,v in contrast.items()})
    old.store("response",dict(arms=table,interactions=out,regions=regions))


def main():
    assert sys.argv[1:] in (["--assemble"],["--public"])
    old.loads("exchange",ARMS)
    records=old.read(HERE/"exchange-records.json")
    summary=old.read(HERE/"exchange-summary.json")["methods"]
    if sys.argv[1]=="--assemble":
        old.store("profiles",{c:old.read(HERE/(c+"-inventory.json")) for c in old.CASES})
    inspect(records,summary,old.read(HERE/"profiles.json"))
    scripts=["eligible.py","section_trial.py","local_water.py","verify_case.py","benchcase.py"]
    reports=["exchange-records","exchange-summary","response","profiles"]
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
        "bay_lake_pressure_20261229/reproduce.md","bay_reaches_20261229/admittance.py",
        "bay_lake_banks_20261229/reproduce.md","bay_lake_banks_20261229/pairing.py",
        "bay_lake_banks_20261229/bank_wedge.py","bay_lake_banks_20261229/exchange-records.json",
        "bay_lake_banks_20261229/distance-records.json"))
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
