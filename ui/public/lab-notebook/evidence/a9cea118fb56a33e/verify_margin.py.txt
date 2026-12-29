"""Rebuild the matched tables from compact public records in a scratch copy."""
import os
from pathlib import Path
from statistics import mean, median
import sys
from compare_path import assemble
from cycle import report

HERE = Path(__file__).resolve().parent
VAL = Path(os.environ.get("VAL", HERE.parent)).resolve()
DRAIN = VAL / "bay_drain_history_20261229"
SUPPLY = VAL / "bay_supply_origin_20261229"
sys.path.insert(0, str(DRAIN))
import review as old


old.HERE = HERE
old.TARGET = "OBI MDM VCU GLE GLC DGL OH4 CSE EMM ANH PCT SSI MAL NSL".split()
GROUPS=("depth","shear","reach","tongue")
ARMS=[k+"_"+str(j) for k in GROUPS for j in (1,2,3)]
PREVIOUS=VAL/"bay_bank_excursion_20261229"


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


def classify(x):
    # The sign of the paired sum-of-squares change has to survive the
    # perturbation. Ties count as undecided in both directions.
    magnitude=abs(x["score"])
    limit=100.*magnitude/x["independent"] if x["independent"]>0 else None
    return dict(positive=x["score"]>0,negative=x["score"]<0,tie_threshold_percent=limit,
                independent=magnitude>.01*x["independent"],
                constant=magnitude>.01*x["systematic"],
                omitted=x["without_one"]>0,
                single=magnitude>.01*x["single"],typical=x["typical"]>0)


def robustness(values):
    assert values
    signs=[classify(x) for x in values]
    report=dict(n=len(values))
    for direction in ("positive","negative"):
        group=[s for s in signs if s[direction]]
        report[direction]=dict(count=len(group))
        for check in ("independent","constant","omitted","single","typical"):
            report[direction][check]=sum(s[check] for s in group)
        critical=[z["tie_threshold_percent"] for z in group if z["tie_threshold_percent"] is not None]
        report[direction]["median_tie_percent"]=median(critical) if critical else None
        report[direction]["no_finite_tie"]=len(group)-len(critical)
    return report


def paired(a,b):
    return {k:a[k] for k in b}


def identical(a,b,keys):
    assert all(a[k]==b[k] for k in keys)


def inspect(records,summary,surveys,bounds):
    baseline=old.read(PREVIOUS/"exchange-records.json")
    assert set(records)==set(surveys)==set(bounds)==set(old.CASES)
    regions={}
    interaction=[]
    sides=[]
    peak_error=0.
    for c,runs in records.items():
        ref=runs["control"]
        assert ref==baseline[c]["control"] and set(runs)==set(ARMS+["control"])
        previous=baseline[c]["link_1"]["audit"]
        assert set(surveys[c])=={"205","206","213","297"}
        regions[c]={}
        for uid,row in surveys[c].items():
            assert row["used"]+row["narrow"]+row["outside"]==row["sections"]
            assert row["used"]>0
            assert 0<row["low"]<row["mean"]<row["high"] and row["radius"]>0
            assert 0<=row["fraction"]<1. and len(row["checksum"])==64
            regions[c][uid]=paired(row,["used","sections","narrow","outside","grid_gap","fraction",
                                       "fraction_low","fraction_high","width","depth","length"])
        for name,trial in runs.items():
            b=trial["budget"]
            assert b["assimilated"]==0
            assert abs(b["mass_start"]/ref["budget"]["mass_start"]-1.)<1.e-12
            assert trial["minimum"]>=0 and trial["pool"]["minimum"]>=0
            assert abs(b["unaccounted"]/b["mass_start"])<1.e-6
            assert abs(trial["residual"]-abs(b["unaccounted"]/b["mass_start"]))<1.e-14
            peak_error=max(peak_error,trial["residual"])
            if name=="control":
                continue
            other=[]
            if name.startswith("reach"):
                other=["206","213"]
                if name=="reach_3":
                    other.append("297")
            audit=trial["audit"]
            assert set(audit)==set(["banks","west","cut","geometry"]+other)
            ch=audit["geometry"]["channels"]
            original=previous["geometry"]["channels"]
            assert set(ch)==set(original)
            for key,item in ch.items():
                if name=="shear_3" and key=="205":
                    assert item==dict(original[key],after=item["prior"],extra=0.)
                else:
                    assert item==original[key]
            for k in ["cut","west"]+other+["banks"]:
                x=audit[k]
                assert min(x["initial_mass"],x["final_mass"])>=0
                assert 0<=x["water_error"]<1.e-4
                rise="charged" if k=="banks" else "entered"
                assert abs(x["initial"]+x[rise]-x["released"]-x["final"])<1.e-4
                if k!="banks":
                    assert x["minimum_ec"]>=0
                sides.append(x["water_error"])
            identical(audit["banks"],previous["banks"],
                      ("channels","maximum","initial","final","charged","released","initial_mass"))
            identified=("maximum","initial","final","entered","released","initial_mass","pressure")
            identical(audit["west"],previous["west"],identified)
            if name.startswith("tongue") or name=="reach_1":
                identical(audit["cut"],previous["cut"],identified)
            if name.startswith("tongue"):
                zone=audit["west"]
                assert len(zone["fractions"])==(3 if name=="tongue_3" else 2)
                assert abs(sum(zone["fractions"])-1.)<1.e-12 and min(zone["fractions"])>0
                assert abs(zone["terminal_out"]-zone["released"]*zone["fractions"][-1])<1.e-6
            elif name!="reach_1":
                identical(audit["cut"]["pressure"],previous["cut"]["pressure"],("seconds","length","depth"))
                if name!="depth_2" and name!="depth_3":
                    identical(audit["cut"],runs["depth_1"]["audit"]["cut"],identified)
                rate=audit["cut"]["blend_mean"]
                assert (rate==0. if name.startswith("depth") else 0.<rate<=1.)
            for band,items in bounds[c][name].items():
                support=trial["bands"][band]
                assert set(items)=={key for key,item in support.items() if item["n"]>=24}
                for key,item in items.items():
                    v=support[key]
                    assert item["n"]==v["n"]
                    gain=item["score"]/item["n"]
                    scale=max(v["prior"]**2,v["after"]**2,1.)
                    assert abs(gain-(v["prior"]**2-v["after"]**2))<1.e-8*scale
                    assert 0<=item["systematic"]<=item["independent"]+1.e-7
                    assert 0<=item["single"]<=item["independent"]+1.e-7
        assert runs["shear_1"]["audit"]["cut"]["blend_mean"]<runs["shear_2"]["audit"]["cut"]["blend_mean"]
        for code,value in runs["reach_2"]["bands"]["whole"].items():
            if value["n"]>=24:
                x,y=(runs[t]["bands"]["whole"][code] for t in ("reach_1","shear_1"))
                other=baseline[c]["link_1"]["bands"]["whole"][code]
                assert x["n"]==y["n"]==other["n"]==value["n"]
                gap=value["shift"]-x["shift"]-y["shift"]+other["shift"]
                interaction.append(dict(case=c,site=code,gap=gap))
    assert len(interaction)==233
    out={"reach_2":dict(mean=mean(abs(v["gap"]) for v in interaction),
                         largest=max(interaction,key=lambda x:abs(x["gap"])))}
    table={}
    for name in ARMS:
        r=summary[name]
        assert r["cases"]==old.CASES and not r["unsupported_aligned"]
        a=r["bands"]["whole"]["all"]
        assert a["periods"]==233 and a["reference_n"]==231 and r["aligned"]["whole"]["periods"]==21
        samples={k:block[name] for k,block in records.items()}
        earlier={key:compare(samples,{k:z[key] for k,z in baseline.items()})
                 for key in ("link_1","link_3","lagoon_2")}
        # Match the unrounded official RMS winner exactly. A subtraction in
        # another order can otherwise turn floating-point ties into wins.
        rows=[]
        for c in bounds:
            for site,h in bounds[c][name]["whole"].items():
                original=records[c][name]["bands"]["whole"][site]
                change=original["prior"]-original["after"]
                if change==0.:
                    rows.append((site,dict(h,score=0.)))
                else:
                    assert change*h["score"]>0
                    rows.append((site,h))
        panel={s:robustness([h for k,h in rows if k==s or s=="all"])
               for s in ("all","DGL","GLE","GLC","EMM","ANH","CSE")}
        assert panel["all"]["n"]==233
        assert panel["all"]["positive"]["count"]==a["reduced"]
        chosen=[runs[name]["audit"] for runs in records.values()]
        amounts={}
        for key in ("cut","west","206","213","297"):
            if key in chosen[0]:
                amounts[key]={k:[z[key][k] for z in chosen] for k in
                              ("maximum","minimum","entered","released","blend_mean","diffusion_error",
                               "terminal_in","terminal_out","fractions","prior_release","new_hours")
                              if k in chosen[0][key]}
        pool={}
        for k in ("mean","combined"):
            d=[runs[name]["pool"][k]-runs["control"]["pool"]["mean"] for runs in records.values()]
            pool[k]=dict(mean=mean(d),minimum=min(d),maximum=max(d))
        per_case={}
        for case in old.CASES:
            scored=[item for item in records[case][name]["bands"]["whole"].values() if item["n"]>=24]
            per_case[case]=mean(x["after"]-x["prior"] for x in scored)
        held_rows=[x for starts in records.values() for x in starts[name]["bands"]["whole"].values()
                   if x["n"]>=24 and x["hold"] is not None]
        assert len(held_rows)==231
        early=records["aug19"][name]["bands"]["d1-2"]["DGL"]
        table[name]=dict(by_site=panel,earlier=earlier,amounts=amounts,august_dgl=early,
                         early_robust=classify(bounds["aug19"][name]["d1-2"]["DGL"]),
                         pool=pool,changes=per_case,holding=old.aggregate(held_rows))
    old.store("response",dict(arms=table,interactions=out,regions=regions,
                              max_water_error=max(sides),max_fractional_error=peak_error))


def main():
    assert sys.argv[1:] in (["--assemble"],["--public"])
    old.loads("exchange",ARMS)
    records=old.read(HERE/"exchange-records.json")
    summary=old.read(HERE/"exchange-summary.json")["methods"]
    if sys.argv[1]=="--assemble":
        old.store("profiles",{c:old.read(HERE/(c+"-depth.json")) for c in old.CASES})
        old.store("readings",{c:{a:old.read(HERE/(c+"-fragility-"+a+".json")) for a in ARMS}
                              for c in old.CASES})
        old.store("crossings",{c:old.read(HERE/(c+"-crossing.json")) for c in old.CASES})
    old.store("path-summary",assemble(old.read(HERE/"crossings.json"),records))
    old.store("cycle-summary",report(old.read(HERE/"levels.json"),old.read(HERE/"crossings.json")))
    inspect(records,summary,old.read(HERE/"profiles.json"),old.read(HERE/"readings.json"))
    scripts=["cycle.py","levels.py","crossing.py","compare_path.py","margin_trial.py","margin_water.py","strip_depth.py","fragility.py","verify_margin.py","bench_margin.py"]
    reports=["levels","cycle-summary","exchange-records","exchange-summary","response","profiles","readings","crossings","path-summary"]
    references=[VAL/"bay_reaches_20261229/analogue-points.csv", VAL/"bay_reaches_20261229/station-clocks.csv",
                DRAIN/"review.py", DRAIN/"chemistry.py", SUPPLY/"loading-records.json",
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
    references.extend(PREVIOUS/k for k in ("reproduce.md","exchange-records.json","profiles.json",
                                           "eligible.py","section_trial.py","local_water.py"))
    references.extend(VAL/path for path in (
        "bay_hybrid_20261228/loop_pressure.py","bay_slough_physics_20261228/resistance_hypothesis.py",
        "bay_montezuma_20261229/discovery-route-map.json"))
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
