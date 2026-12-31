"""Compare the frozen first-day outlet candidates on common December targets."""
from collections import defaultdict
from contextlib import closing
from pathlib import Path
from statistics import median
from math import sqrt
import argparse
import csv
import json

import numpy as np
from assess_route import reference
from fdmr_runner import contest
from predict import START, END
from replay import DAY, digest


def panels(spec, t, observed, threshold):
    launch, pub = int(t[0]-900), spec["publication"]
    date = 1 + (launch-START)//DAY
    elapsed = (t > pub) & (t <= END)
    valid = elapsed & np.isfinite(observed)
    days = (t-pub-1)//DAY + 1
    full = elapsed[-1] and valid.sum() >= .75 * elapsed.sum() and len(set(days[valid])) == 14
    if full:
        yield "full", valid
    matches = valid & (days==1)
    if pub+DAY > END or matches.sum() < 72:
        return
    yield "day1", matches
    if 5 <= date <= 13:
        yield "early", matches
    if 17 <= date <= 27:
        yield "late", matches
    if 28 <= date <= 30:
        yield "newest", matches
    if spec["variability"] > threshold:
        yield "variable", matches
    low, high = spec["limits"]
    if (matches & (observed <= low)).any():
        yield "low", matches & (observed <= low)
    if (matches & (observed >= high)).any():
        yield "high", matches & (observed >= high)


def score(directory, store, publication_table, original):
    receipt = json.loads((directory/"receipt.json").read_text())
    threshold = median(r["variability"] for r in receipt.values())
    collected = defaultdict(list)
    public = {r["issue"]:dict(zip(r["targets"], r["forecast"]["issued"]))
              for line in publication_table.read_text().splitlines()
              if (r:=json.loads(line))["site"] in ("FSB",) and r["param"]=="discharge"}
    true = {}
    with original.open() as f:
        for r in csv.DictReader(f):
            if r["period"] == "winter_dec" and r["speed"]=="1.0" and r["position"]=="withheld" and r["block"]=="full":
                true[(r["run"],r["model"])] = float(r["rmse"])
    for str_issue, meta in receipt.items():
        issue = int(str_issue)
        source = directory / (str_issue+".npz")
        assert digest(source) == meta["sha256"]
        with np.load(source,allow_pickle=False) as packet:
            times = packet["times"]
            assert times[0] == issue+900 and len(times)==1344
            obs = reference(store,"FSB",times)
            candidates = {k[4:]:packet[k] for k in packet.files if k.startswith("FSB_")}
            official = public[issue]
            for key,samples in panels(meta,times,obs,threshold):
                for subset in ("all","public"):
                    mask = samples
                    paths = dict(candidates)
                    if subset == "public":
                        path = np.asarray([official.get(int(t),np.nan) for t in times])
                        mask = samples & np.isfinite(path)
                        paths["issued"] = path
                    if not mask.any():
                        continue
                    errors = {k:v[mask]-obs[mask] for k,v in paths.items()}
                    if key=="full" and subset=="all":
                        for method in ("join","change","hold"):
                            assert abs(sqrt(np.mean(errors[method]**2))-true[str_issue,method]) < 1.e-8
                    collected[key,subset].append((issue,times[mask],errors))
    return collected


def summary(groups):
    for (block,panel), records in sorted(groups.items()):
        for k_group, group in [("pooled",records), *[(str(row[0]),[row]) for row in records]]:
            timestamps = np.concatenate([t for _,t,_ in group])
            delta = np.concatenate([x["change"] for _,_,x in group])
            bad = int(np.argmax(abs(delta)))
            for method in group[0][2]:
                x = np.concatenate([row[method] for _,_,row in group])
                assert np.isfinite(x).all() and len(x)==len(delta)
                yield dict(block=block,panel=panel,start=k_group,starts=len(group),samples=len(x),
                           unique=len(set(timestamps)),method=method,rmse=sqrt(np.mean(x*x)),
                           mae=float(np.mean(abs(x))),bias=float(np.mean(x)),
                           without_worst=sqrt(np.mean(np.delete(x,bad)**2)) if len(x)>1 else None)


def decision(rows):
    index = {(r["block"],r["method"]):r for r in rows if r["start"]=="pooled" and r["panel"]=="all"}
    issues = defaultdict(list)
    for key in ("offset","storage","travelling"):
        for block in ("day1","full","early","late","variable","newest","low","high"):
            base = index.get((block,"change"))
            test = index.get((block,key))
            if not base or not test:
                issues[key].append(block + " coverage")
                continue
            if block=="day1":
                for against in ("hold","change"):
                    ref = index[block,against]
                    if test["rmse"] > .99*ref["rmse"] or test["mae"] >= ref["mae"]:
                        issues[key].append("day one vs " + against)
            elif block in ("early","late"):
                if test["rmse"] >= base["rmse"]:
                    issues[key].append(block)
            elif test["rmse"] > base["rmse"]*1.05:
                issues[key].append(block+" protection")
            if block=="full" and test["rmse"] >= index[block,"join"]["rmse"]:
                issues[key].append("lost overall gain")
    return {key:issues[key] for key in ("offset","storage","travelling")}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for key in ("folder","store","published","controls"):
        parser.add_argument(key,type=Path)
    args = parser.parse_args()
    with closing(contest._read_only(args.store.resolve())) as db:
        rows = list(summary(score(args.folder,db,args.published,args.controls)))
    failures = decision(rows)
    print(failures)
    (args.folder/"failures.json").write_text(json.dumps(failures,indent=2)+"\n")
    for name,aggregate in (("summary.csv",True),("starts.csv",False)):
        with (args.folder/name).open("x",newline="") as f:
            out=csv.DictWriter(f,fieldnames=rows[0].keys(),lineterminator="\n")
            out.writeheader()
            out.writerows(r for r in rows if (r["start"]=="pooled")==aggregate)


if __name__=="__main__":
    main()
