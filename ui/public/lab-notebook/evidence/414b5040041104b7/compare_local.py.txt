"""Compare station alternatives on the exact earlier verification windows."""
from contextlib import closing
from pathlib import Path
from tempfile import TemporaryDirectory
import argparse
import csv
import json

from fdmr_runner import contest
from pairs import digest
from verify_time import scores
from local_memory import NEW,EARLIER
from verify_arrivals import reproduce,DAYS,PARTS


def test_controls(part,stations):
    index={(r["area"],r["variable"],r["block"],r["model"],r["source"],r["site"]):r for r in stations}
    n=0
    with (EARLIER.parent/"stations.csv").open() as f:
        for row in csv.DictReader(f):
            if row["part"]!=part:
                continue
            key=tuple(row[k] for k in ("area","variable","block","model","source","site"))
            ref=index[key]
            assert ref["pairs"]==int(row["pairs"]) and ref["starts"]==int(row["starts"])
            assert all(abs(ref[k]-float(row[k]))<1.e-8 for k in ("rmse","mae","bias"))
            n+=1
    return n


def evaluate(grouped):
    index={(r["block"],r["model"]):r for r in grouped
           if r["area"]=="delta" and r["variable"]=="specific_conductance"}
    failed={}
    for name in NEW:
        gates=[]
        gains=0
        for block in DAYS:
            r=index[block,name]
            for k in ("issued","hold","DSM2"):
                if r["rmse"]>=index[block,k]["rmse"]:
                    gates.append(block+" versus "+k)
            prior=index[block,"strictTrend"]
            if r["rmse"]>prior["rmse"] or r["mae"]>prior["mae"]*1.05:
                gates.append(block+" previous trend")
            if 2*r["wins_hold"]<=r["stations"]:
                gates.append(block+" minority versus hold")
            if r["rmse"]<index[block,"phaseClock"]["rmse"]:
                gains+=1
            for side in ("low","high","exact"):
                b=block+"/"+side
                x=index.get((b,name))
                old=index.get((b,"strictTrend"))
                multiplier=1. if side=="exact" else 1.05
                if not x or not old or x["rmse"]>multiplier*old["rmse"]:
                    gates.append(b+" protection")
        if index["day14",name]["rmse"]>index["day14","strictTrend"]["rmse"]:
            gates.append("day 14")
        if index["newestAll",name]["rmse"]>=index["newestAll","hold"]["rmse"]:
            gates.append("all recent issues versus hold")
        if gains<2:
            gates.append("phase gains")
        failed[name]=gates
    return failed


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("folder",type=Path)
    p.add_argument("store",type=Path)
    args=p.parse_args()
    frozen=args.folder/"forecast.jsonl"
    proof=json.loads((args.folder/"receipt.json").read_text())
    assert digest(frozen)==proof["predictions"]
    with closing(contest._read_only((args.store/"ledger/sf-bay-delta.sqlite").resolve())) as ledger, closing(
            contest._read_only((args.store/"fdmr.sqlite").resolve())) as obs, TemporaryDirectory(dir=args.folder) as tmp:
        (all_stations,results),_=scores(frozen,ledger,obs)
        basic=reproduce(results)
        controls=test_controls("all",all_stations)
        for part in PARTS[1:]:
            target=Path(tmp)/part
            with target.open("x") as f:
                for line in frozen.read_text().splitlines():
                    if json.loads(line)[part]:
                        f.write(line+"\n")
            (stations,_),_=scores(target,ledger,obs)
            controls+=test_controls(part,stations)
    failed=evaluate(results)
    print("earlier groups and station rows",basic,controls,failed)
    (args.folder/"checks.json").write_text(json.dumps(dict(groups=basic,station_rows=controls,failed=failed),indent=2)+"\n")
    for filename,rows in (("summary.csv",results),("stations.csv",all_stations)):
        with (args.folder/filename).open("x",newline="") as f:
            writer=csv.DictWriter(f,fieldnames=rows[0],lineterminator="\n")
            writer.writeheader()
            writer.writerows(r for r in rows if "/" not in r["block"] or
                             (filename=="summary.csv" and r["block"].split("/",1)[1] in ("low","high","exact")))


if __name__=="__main__":
    main()
