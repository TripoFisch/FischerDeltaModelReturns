"""Keep storage-only effects, routing and survey uncertainty separate in every test."""
from pathlib import Path
from unittest.mock import patch
import json
import math
import shutil
import sys

from control import DAYS,digest
from gate_check import write
from grade_marsh import SCORES,check_flux,summarize_case,rows,tide
from high_stage import high_scores
import island_grade
from marsh_flow import SECTIONS
from tract_run import read,LIBERTY,METHODS,CASES,VARIANTS,BASIN
from tradeoffs import summarize,comparisons


INHERITED = ("plain","paired","stair","alternate")
OPTIONS = (*INHERITED[:-1],*METHODS)


def cases():
    for route in CASES:
        for variant in VARIANTS:
            yield route,variant,route+"-"+variant


def controls(route,variant,out):
    if route=="aggregate":
        return LIBERTY/("depth-"+variant)
    assert route in CASES
    return out/("aggregate-"+variant)


def budget(item,geo,route):
    check_flux(item["storage"])
    if route=="aggregate":
        assert "tract" not in item and BASIN not in item["surfaces"]
        return
    tract = item["tract"]
    assert item["storage"]["liberty"]["initial_m"]==tract["initial_m"]
    shape = tract["exchanges"]
    assert set(shape)==({"south","north"} if route=="through" else {route})
    volume = gross = 0.
    for name,arm in shape.items():
        link = geo["links"][name]
        assert link["node"]==arm["node"] and link["coefficient"]==arm["coefficient"]
        assert min(arm["inward_m3"],arm["outward_m3"])>=0.
        volume += arm["inward_m3"]-arm["outward_m3"]
        gross += arm["inward_m3"]+arm["outward_m3"]
    assert math.isclose(gross,tract["gross_m3"],rel_tol=1.e-11)
    assert math.isclose(tract["end_m3"]-tract["initial_m3"]-volume,tract["integrated_m3"],abs_tol=.001)


def screen(raw,liberty,section,geo):
    for route,variant,key in cases():
        depth = "depth-"+variant
        controls = read(SECTIONS/variant/"receipt.json")
        comparative = read(LIBERTY/depth/"receipt.json")
        assert all(m in controls["allowed"] and m in comparative["allowed"] for m in METHODS)
        for day in DAYS:
            for m in METHODS:
                for folder,proof in ((section/variant,controls),(liberty/depth,comparative)):
                    name = day+"-"+m
                    record = proof["details"][day][m]
                    assert record==read(folder/(name+".json"))
                    assert record["projection"]==digest(folder/(name+".npz"))
                trial = read(raw/key/(name+".json"))
                if trial["solver"]:
                    assert trial["projection"]==digest(raw/key/(name+".npz"))
                    assert trial["storage"]["variant"]==variant and trial["storage"]["partition"]==route
                    budget(trial,geo,route)
                else:
                    assert trial["failure"]
            for control in INHERITED:
                src = section/variant/(day+"-"+control+".json")
                assert read(src)==controls["details"][day][control]
                for p in (src,src.with_suffix(".npz")):
                    q = raw/key/p.name
                    if not q.exists():
                        shutil.copyfile(p,q)
                    assert digest(p)==digest(q)


def allocation(folder,m):
    data = read(folder/"receipt.json")
    if m not in data["allowed"]:
        return
    for period,days in island_grade.PERIODS.items():
        if period=="six":
            continue
        amounts = {"south":0.,"north":0.}
        for d in days:
            tr = data["details"][d][m].get("tract")
            if not tr:
                return
            for k,x in tr["exchanges"].items():
                amounts[k] += x["inward_m3"]+x["outward_m3"]
        total = sum(amounts.values())
        assert total>0.
        yield dict(method=m,period=period,south_m3=amounts["south"],north_m3=amounts["north"],
                   south_fraction=amounts["south"]/total)


def eligibility(original,current,m):
    tests = read(current/"decision.json")
    previous = read(original/"decision.json")
    if m not in tests or m not in previous:
        return dict(eligible=False,passed=False)
    result = summarize_case(original,current,m)
    for row in tide(original,current,m):
        if m=="coupled" and row["period"]=="prior":
            continue
        tag = "_".join((row["period"],row["location"],row["site"]))
        result["checks"][tag+"_timing"] = row["phase_min"]<=row["phase_old_min"]
    result["passed"] = all(result["checks"].values())
    return result


def conclusion(out):
    details = {}
    for route,variant,key in cases():
        current = out/key
        record = details[key] = {}
        previous = controls(route,variant,out)
        for m in METHODS:
            main = eligibility(previous,current,m)
            third = eligibility(SECTIONS/variant,current,m)
            sea = [r["south_fraction"] for r in allocation(current,m)]
            exchange = route!="through" or (len(sea)==2 and min(sea)>.5)
            record[m] = dict(route=main,third=third,south_dominates=exchange,
                             passed=main["passed"] and third["passed"] and exchange)
    robust = {a:{m:all(details[a+"-"+b][m]["passed"] for b in VARIANTS)
                 for m in METHODS} for a in CASES}
    return dict(details=details,robust=robust)


def relative(original,current,operation):
    first = read(original/"decision.json")
    second = read(current/"decision.json")
    return [r for m in METHODS if m in first and m in second for r in operation(original,current,m)]


def main(private,lab,reference,spur,section,liberty,raw,out):
    geo = read(raw/"sections.json")
    screen(raw,liberty,section,geo)
    out.mkdir(mode=0o700)
    shutil.copyfile(raw/"sections.json",out/"sections.json")
    for route,variant,key in cases():
        folder = out/key
        with patch.object(island_grade,"OPTIONS",OPTIONS):
            island_grade.grade(private,lab,reference,spur,raw/key,folder)
        high_scores(raw/key,reference,spur,private,lab,folder)
        summary = list(summarize(list(comparisons(rows(folder/"pooled.csv")))))
        write(folder/"network.csv",summary)
        transfer = [r for m in METHODS for r in allocation(folder,m)]
        if transfer:
            write(folder/"shares.csv",transfer)
        for other,tag in ((controls(route,variant,out),"route"),(SECTIONS/variant,"third")):
            for table,operation in SCORES.items():
                report = relative(other,folder,operation)
                if report:
                    write(folder/(tag+"_"+table+".csv"),report)
    book = conclusion(out)
    (out/"decision.json").write_text(json.dumps(book,indent=2,allow_nan=False)+"\n")
    print(book["robust"])


if __name__=="__main__":
    main(*(Path(p) for p in sys.argv[1:]))
