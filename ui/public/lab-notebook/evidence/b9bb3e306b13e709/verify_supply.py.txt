"""Recalculate the matched comparisons using only public block and site summaries."""
import math
import os
from pathlib import Path
from statistics import mean
import sys
from distance_check import compare

HERE=Path(__file__).resolve().parent
VAL=Path(os.environ.get("VAL", HERE.parent)).resolve()
DRAIN=VAL/"bay_drain_history_20261229"
SUPPLY=VAL/"bay_supply_origin_20261229"
sys.path.insert(0,str(DRAIN))
import review as old


old.HERE=HERE
old.TARGET="DGL GLE ORX GLC DBI DBD OBI MDM VCU EMM ANH CSE".split()
TAGS="initial supplied unit vernalis drains other".split()
TESTS="interval nearby balanced".split()
PAIRS=("DGL_GLE","ORX_DGL","GLE_GLC")
NAMES=["control"]+TAGS+TESTS


def block_set(case,pair,runs):
    rows=[]
    prior=-1
    for j,ref in enumerate(runs["control"]["blocks"][pair]):
        assert prior<ref["block"]<13 and 80<=ref["n"]<=100
        prior=ref["block"]
        row=dict(case=case,n=ref["n"],block=ref["block"],observed=ref["observed"])
        for a in NAMES:
            arm=runs[a]["blocks"][pair]
            assert len(arm)==len(runs["control"]["blocks"][pair])
            item=arm[j]
            assert all(item[k]==row[k] for k in ("n","block","observed"))
            row[a]=item["mean"]
        row["bias"]=row["control"]-row["observed"]
        row["gap"]=row["initial"]+row["supplied"]-row["control"]
        row["split_gap"]=row["drains"]+row["vernalis"]+row["other"]-row["supplied"]
        rows.append(row)
    return rows


def stats(rows):
    if not rows:
        return dict(n=0,blocks=0)
    n=sum(r["n"] for r in rows)
    def weighted(k):
        return sum(r[k]*r["n"] for r in rows)/n
    x={k:weighted(k) for k in NAMES+["observed","bias","gap","split_gap"]}
    out=dict(n=n,blocks=len(rows),means=x,
             high=sum(r["bias"]>0 for r in rows),low=sum(r["bias"]<0 for r in rows),
             max_gap=max(abs(r["gap"]) for r in rows),
             max_split_gap=max(abs(r["split_gap"]) for r in rows))
    # These counters are per block, not weighted by the number of
    # observations. Require the original result to be high as well.
    for key in ("initial","supplied"):
        out[key+"_above"]=sum(min(r[key],r["control"])>r["observed"] for r in rows)
        out[key+"_robust"]=sum(min(r[key],r["control"])>1.01*r["observed"]+abs(r["gap"]) for r in rows)
    out["trials"]={a:dict(bias=x[a]-x["observed"],
                           rms=math.sqrt(sum(r["n"]*(r[a]-r["observed"])**2 for r in rows)/n))
                   for a in ["control"]+TESTS}
    return out


def report_sources(runs):
    levels=old.read(VAL/"bay_margin_path_20261229/levels.json")
    report={}
    for pair in PAIRS:
        groups={s:[] for s in ("all","first","last","week2")}
        cases={}
        for c,arms in runs.items():
            rows=block_set(c,pair,arms)
            sample={"all":rows,"first":rows[:2],"last":rows[-2:],
                    "week2":[z for z in rows if z["block"]*25>=168]}
            current={label:stats(values) for label,values in sample.items()}
            cases[c]=current
            for label,values in sample.items():
                groups[label].extend(values)
            linked=levels[c][pair]["tide"]["shared"]
            a=current["all"]
            assert a["n"]==linked["n"] and a["blocks"]==linked["blocks"]
            if a["n"]>0:
                assert abs(a["means"]["bias"]-linked["bias"])<1.e-7
                # Sum of squares from 25 h means reproduces the fixed and
                # drifting shared components of the previous error identity.
                energy=a["n"]*a["trials"]["control"]["rms"]**2
                assert abs(energy-linked["fixed"]-linked["slow"])<1.e-5
        report[pair]=dict(cases=cases,pooled={label:stats(x) for label,x in groups.items()})
    return report


def chemistry(runs,matched):
    data={}
    for a in TESTS:
        score=matched[a]
        assert score["cases"]==old.CASES and not score["unsupported_aligned"]
        whole=score["bands"]["whole"]
        assert whole["all"]["periods"]==233 and whole["all"]["reference_n"]==231
        assert score["aligned"]["whole"]["periods"]==21
        rows=[]; outlets={}
        for c,arms in runs.items():
            run=arms[a]
            supply=run["chemistry"]
            inputs=supply["inputs"]
            full=arms["interval"]["chemistry"]["inputs"]
            assert set(inputs)=={k for k,v in full.items() if v["hours"]<=(25 if a=="nearby" else 120)}
            for k,item in inputs.items():
                assert 0<=item["hours"]<=(25 if a=="nearby" else 120)
                assert len(item["years"])>=4 and 1985<=min(item["years"])<=max(item["years"])<=2004
                path=[int(k.split("_")[-1])]+item["links"]
                assert len(set(path))==len(path) and path[-1]==171
                if a=="balanced":
                    assert supply["max_step_fraction"]<1.e-12
            points=run["bands"]["whole"]
            accepted=[x for x in points.values() if x["n"]>=24]
            rows.extend(x for x in accepted if x["hold"] is not None)
            outlets[c]=dict(donors=len(inputs),active=sum(v["volume"]>0 for v in inputs.values()),
                   changed=sum(v["volume"]>0 and abs(v["altered"]-v["original"])>1.e-8 for v in inputs.values()),
                   load=supply.get("change_fraction"),station_change=mean(x["after"]-x["prior"] for x in accepted))
        data[a]=dict(outlets=outlets,holding=old.aggregate(rows))
    return data


def check(loaded,tags,matched):
    baseline=old.read(SUPPLY/"loading-records.json")
    assert set(loaded)==set(tags)==set(old.CASES)
    all_runs={c:{**loaded[c],**tags[c]} for c in old.CASES}
    errors=[]
    for c,runs in all_runs.items():
        ref=runs["control"]
        assert set(runs)==set(NAMES)
        for a,arm in runs.items():
            assert arm["arm"]==a and arm["case"]==c
            for k in ("base","times","observed","water"):
                assert arm[k]==ref[k]==baseline[c]["control"][k]
            assert arm["issue"]==ref["issue"]
            assert arm["end"]==ref["end"]
            assert arm["end"]-arm["issue"]==3600*(332 if c=="nov19" else 336)
            assert arm["budget"].get("assimilated",0.)==0
            errors.append(old.budget(arm))
            expected=0. if a in TAGS and a!="initial" else ref["budget"]["mass_start"]
            assert arm["budget"]["mass_start"]==expected
        assert runs["initial"]["budget"]["in"]==0.
        assert math.isclose(runs["supplied"]["budget"]["in"],ref["budget"]["in"],rel_tol=1.e-8)
        total=sum(runs[k]["budget"]["in"] for k in ("drains","vernalis","other"))
        assert math.isclose(total,ref["budget"]["in"],rel_tol=1.e-8)
    out=dict(number=len(errors),max_fractional_error=max(errors),
             pairs=report_sources(all_runs),drain_tests=chemistry(all_runs,matched))
    old.store("summary",out)


def main():
    assert sys.argv[1:] in (["--assemble"],["--public"])
    old.loads("load",TESTS)
    if "--assemble" in sys.argv:
        old.store("sources",{c:{a:old.read(HERE/(c+"-load-"+a+".json")) for a in TAGS}
                             for c in old.CASES})
    check(old.read(HERE/"load-records.json"),old.read(HERE/"sources.json"),
          old.read(HERE/"load-summary.json")["methods"])
    scripts=["corridor.py","water_supply.py","verify_supply.py","bench_supply.py"]
    results=["sources","summary","load-records","load-summary"]
    inputs=[old.REG,old.QUAL,DRAIN/"review.py",DRAIN/"chemistry.py",SUPPLY/"loading-records.json",
            SUPPLY/"source_tag.py",VAL/"bay_margin_path_20261229/levels.json",
            VAL/"land_drains/measured.csv",VAL/"land_drains/stations.json",
            VAL/"bay_reaches_20261229/station-clocks.csv",VAL/"bay_tidal_flux_20261228/warm.py"]
    if "--assemble" in sys.argv:
        old.store("distance",{c:old.read(HERE/(c+"-distance.json")) for c in old.CASES})
    old.store("distance-summary",compare(old.read(HERE/"distance.json"),
                          old.read(HERE/"sources.json"),old.read(HERE/"load-records.json")))
    scripts.extend(["distance.py","distance_check.py"])
    results.extend(["distance","distance-summary"])
    inputs.extend([VAL/"bay_reaches_20261229/coupled.py",VAL/"bay_marsh_restart_20261228/solve.py"])
    digest=dict(scripts={p:old.receipt(HERE/p) for p in scripts},
                results={k:old.receipt(HERE/(k+".json")) for k in results},
                inputs={p.resolve().relative_to(VAL).as_posix():old.receipt(p) for p in inputs})
    if "--assemble" in sys.argv:
        old.store("receipts",digest)
    else:
        assert old.read(HERE/"receipts.json")==digest
        print("Matched",len(scripts),"scripts,",len(results),"tables and",len(inputs),"references.")


if __name__=="__main__":
    main()
