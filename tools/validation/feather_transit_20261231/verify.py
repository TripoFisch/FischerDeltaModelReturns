"""Compare the three new outlet forecasts against the fixed December controls."""
from contextlib import closing
import argparse
import csv
import json
from pathlib import Path

import numpy as np
from assess_route import reference
from evaluate import score, summary
from fdmr_runner import contest
from predict import END
from replay import H, DAY, digest

NEW = ("transit", "branch", "sparse")


def expanded(folder, db, publication, original):
    groups = score(folder, db, publication, original)
    info = json.loads((folder/"receipt.json").read_text())
    for panel in ("all", "public"):
        for block, windows in (("day1", [("first_half",0,12),("second_half",12,24)]),
                               ("full", [("days2_7",24,168),("days8_14",168,336)])):
            for issue, t, errors in groups[block,panel]:
                elapsed = t-info[str(issue)]["publication"]
                for label, start, end in windows:
                    keep = (elapsed>start*H) & (elapsed<=end*H)
                    if keep.any():
                        groups[label,panel].append((issue,t[keep],{k:v[keep] for k,v in errors.items()}))
    for identifier, spec in info.items():
        pub = spec["publication"]
        if pub+DAY<=END:
            continue
        path = folder/(identifier+".npz")
        assert digest(path)==spec["sha256"]
        with np.load(path,allow_pickle=False) as packet:
            t = packet["times"]
            obs = reference(db,"FSB",t)
            valid = (t>pub)&(t<=END)&np.isfinite(obs)
            if valid.any():
                err = {k[4:]:packet[k][valid]-obs[valid] for k in packet.files if k.startswith("FSB_")}
                groups["partial","all"].append((int(identifier),t[valid],err))
    return groups


def gates(rows):
    index = {(r["block"],r["panel"],r["method"]):r for r in rows if r["start"]=="pooled"}
    report = {}
    for key in NEW:
        failures = []
        for block in ("day1","full","early","late","variable","newest","low","high","days2_7","days8_14"):
            row = index.get((block,"all",key))
            if not row:
                failures.append(block+" coverage")
                continue
            base = index[block,"all","change"]
            if block=="day1":
                for model in ("change","hold"):
                    ref = index[block,"all",model]
                    if row["rmse"]>.99*ref["rmse"] or row["mae"]>=ref["mae"]:
                        failures.append(block+" relative to "+model)
                pub = index.get((block,"public","issued"))
                paired = index.get((block,"public",key))
                if not pub or not paired or any(paired[m]>pub[m] for m in ("rmse","mae")):
                    failures.append("public first day")
            elif block in ("early","late"):
                if row["rmse"]>=base["rmse"]:
                    failures.append(block)
            elif row["rmse"]>1.05*base["rmse"]:
                failures.append(block+" protection")
            if block=="full" and any(row["rmse"]>=index[block,"all",m]["rmse"] for m in ("join","hold")):
                failures.append("overall protection")
        scores = {(r["start"],r["method"]):r for r in rows
                  if r["panel"]=="all" and r["block"]=="day1" and r["start"]!="pooled"}
        wins = {}
        for metric in ("rmse","mae"):
            d = np.array([scores[i,key][metric]-scores[i,"hold"][metric] for i,k in scores if k==key])
            wins[metric] = dict(better=int((d<0.).sum()),equal=int((d==0.).sum()),worse=int((d>0.).sum()))
        report[key] = dict(failed=failures,versus_hold_day1=wins)
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for key in ("folder","store","published","controls"):
        parser.add_argument(key,type=Path)
    args=parser.parse_args()
    with closing(contest._read_only(args.store.resolve())) as db:
        table = list(summary(expanded(args.folder,db,args.published,args.controls)))
    report = gates(table)
    print(report)
    (args.folder/"gates.json").write_text(json.dumps(report,indent=2)+"\n")
    for filename, aggregate in (("summary.csv",True),("starts.csv",False)):
        with (args.folder/filename).open("x",newline="") as f:
            w = csv.DictWriter(f,fieldnames=table[0].keys(),lineterminator="\n")
            w.writeheader()
            w.writerows(r for r in table if (r["start"]=="pooled")==aggregate
                        and (aggregate or r["block"] in ("day1","full","partial")))


if __name__=="__main__":
    main()
