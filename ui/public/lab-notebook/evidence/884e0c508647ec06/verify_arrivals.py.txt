"""Verify the sealed Delta changes with the prior clock, controls and exact-time checks."""
from contextlib import closing
from pathlib import Path
from tempfile import TemporaryDirectory
import argparse
import csv
import json

from fdmr_runner import contest
from pairs import digest
from verify_time import scores
from launch import BASE

CONTROL=("issued","DSM2","hold","tide","strictTrend","phaseClock")
MODELS=(*CONTROL,"anchor","travel","agreement","unguarded","unguardedAgreement")
DAYS=("full","late","newest")
PARTS=("all","connected","active")


def reproduce(rows):
    index={(r["area"],r["variable"],r["block"],r["model"]):r for r in rows}
    count=0
    with (BASE/"summary.csv").open() as f:
        for r in csv.DictReader(f):
            current=index[r["area"],r["variable"],r["block"],r["model"]]
            assert int(r["stations"])==current["stations"] and int(r["pairs"])==current["pairs"]
            for k in ("rmse","mae"):
                assert abs(float(r[k])-current[k])<1.e-9
            count+=1
    return count


def compact(part,stations,summary):
    data={(v["area"],v["variable"],v["block"],v["model"],v["source"],v["site"]):v["rmse"] for v in stations}
    for row in summary:
        block=row["block"]
        if block.split("/",1)[0] not in (*DAYS,"newestAll","day14") or row["model"] not in MODELS:
            continue
        if "/" in block and block.split("/",1)[1] not in ("low","high","exact"):
            continue
        area,variable,method=row["area"],row["variable"],row["model"]
        group=[m for m in stations if (m["area"],m["variable"],m["block"],m["model"])==
               (area,variable,block,method)]
        wins=sum(v["rmse"]<data[area,variable,block,"phaseClock",v["source"],v["site"]] for v in group)
        yield dict(part=part,**row,wins_phase=wins)


def checks(summary):
    index={(r["part"],r["block"],r["model"]):r for r in summary
           if r["area"]=="delta" and r["variable"]=="specific_conductance"}
    failures=[]
    for block in DAYS:
        active=index.get(("active",block,"agreement"))
        phase=index.get(("active",block,"phaseClock"))
        if not active or not phase or active["stations"]<3:
            failures.append(block+" insufficient active stations")
        elif any(active[v]>=phase[v] for v in ("rmse","mae")) or 2*active["wins_phase"]<=active["stations"]:
            failures.append(block+" failed to improve on phase")
        base=index["all",block,"agreement"]
        for k in ("issued","hold","DSM2"):
            if base["rmse"]>=index["all",block,k]["rmse"]:
                failures.append(block+" versus "+k)
        for suffix in ("","/exact","/low","/high"):
            alternative=index.get(("all",block+suffix,"agreement"))
            original=index.get(("all",block+suffix,"strictTrend"))
            factor=1. if suffix=="/exact" else 1.05
            if not alternative or not original or alternative["rmse"]>factor*original["rmse"]:
                failures.append(block+suffix+" protection")
    if index["all","day14","agreement"]["rmse"]>index["all","day14","strictTrend"]["rmse"]:
        failures.append("day14")
    return failures


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("folder",type=Path)
    p.add_argument("store",type=Path)
    args=p.parse_args()
    frozen=args.folder/"forecast.jsonl"
    proof=json.loads((args.folder/"receipt.json").read_text())
    assert proof["predictions"]==digest(frozen)
    table=[]
    station_rows=[]
    with closing(contest._read_only((args.store/"ledger/sf-bay-delta.sqlite").resolve())) as ledger, closing(
            contest._read_only((args.store/"fdmr.sqlite").resolve())) as obs, TemporaryDirectory(dir=args.folder) as d:
        for part in PARTS:
            path=frozen
            if part!="all":
                path=Path(d)/(part+".jsonl")
                with path.open("x") as tmp:
                    for line in frozen.read_text().splitlines():
                        if json.loads(line)[part]:
                            tmp.write(line+"\n")
            (stations,summary),_=scores(path,ledger,obs)
            if part=="all":
                count=reproduce(summary)
            table.extend(compact(part,stations,summary))
            station_rows.extend(dict(part=part,**row) for row in stations if "/" not in row["block"]
                                and row["model"] in MODELS)
    failures=checks(table)
    print(count,failures)
    (args.folder/"checks.json").write_text(json.dumps(dict(control_rows=count,failed=failures),indent=2)+"\n")
    for key,rows in (("stations.csv",station_rows),("summary.csv",table)):
        with (args.folder/key).open("x",newline="") as f:
            output=csv.DictWriter(f,fieldnames=rows[0],lineterminator="\n")
            output.writeheader()
            output.writerows(rows)


if __name__=="__main__":
    main()
