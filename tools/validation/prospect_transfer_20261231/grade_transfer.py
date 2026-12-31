"""Pool only supported starts on the same clock for each public station and quantity."""
from collections import defaultdict
import csv
import json
from pathlib import Path
import sys

import numpy as np
from transfer_sources import STATIONS, SLOUGHS, instruments, STARTS, sha
from fork_grade import score
from gate_check import write
from freeze_transfer import SCHEMES,ROOT
from fork_project import DATES
import taper

PERIODS = {"prior":("08-19","09-03"), "october":("10-03","10-18"),
           "november":("11-02","11-19"), "additional_later":("10-18","11-19"),
           "all_later":("10-03","10-18","11-02","11-19")}
BASE = ("base","dsm")


def rows(path):
    with path.open() as f:
        return list(csv.DictReader(f))


def earlier():
    combined = {}
    for study,modes in (("storage",("both",)),("passage",("plan","connected","separate")),
                        ("taper",taper.OPTIONS)):
        folder = ROOT/("prospect_"+study+"_20261231")
        for name in ("starts","public","periods"):
            for r in rows(folder/(name+".csv")):
                place,method = r["station"],r["method"]
                if method not in (*BASE,*modes) or r.get("period","all")!="all":
                    continue
                if name=="starts" and place not in ("SUT","SSS","GSS","DLC"):
                    continue
                if name=="periods" and place not in ("MIR","RYF","SGG"):
                    continue
                k = r.get("field",r.get("measure"))
                k = "stage" if k=="gage_height" else k
                day = next(d for d,label in DATES.items() if label==r["start"])
                n = int(r["n"])
                supported = r.get("valid",r.get("support",str(n>=1008)))=="True"
                assert supported==(n>=1008)
                sign = place in ("SUT","SSS") and k=="discharge"
                value = dict(start=day,station=place,method=method,field=k,n=n,supported=supported,
                             rmse=float(r["rmse"]),strong=int(r["strong"]) if sign else None,
                             opposed=int(r["opposed"]) if sign else None)
                key = day,place,k,method
                if key in combined:
                    assert method in BASE and combined[key]==value
                combined[key] = value
    return list(combined.values())


def added(out,source):
    inputs = json.loads((out/"sources.json").read_bytes())
    for name,item in inputs["pages"].items():
        assert sha(source/name)==item["sha256"]
    for r in rows(out/"signs.csv"):
        if r["station"] in ("MIR","RYF","SGG"):
            assert float(r["mean_product"])>0 and int(r["conflicts"])==0
    cases = json.loads((out/"receipt.json").read_bytes())
    for day in STARTS:
        page = out/(day+".npz")
        assert sha(page)==cases[day]["predictions"]
        with np.load(page,allow_pickle=False) as files:
            t = files["t"]
            obs = instruments(day,t,source)
            fields = {m:files[m] for m in (*BASE,*SCHEMES)}
        for j,s in enumerate(STATIONS):
            z,q,v = (obs[s,k] for k in (1,20,21))
            good = np.isfinite(z+q+v)
            strong = good & (abs(q)>5.) & (abs(v)>.05) & (q*v>0)
            for k,field in enumerate(("discharge","stage")):
                y = z if k else q
                if s in SLOUGHS:
                    y = np.where(good,y,np.nan)
                methods = {m:a[:,j,k] for m,a in fields.items()}
                detail = score(y,methods,bool(k))
                for period,idx in (("all",slice(None)),("week1",slice(0,672)),("week2",slice(672,None))):
                    subset = detail[period]
                    n = int(subset["n"])
                    for m,x in subset["models"].items():
                        now = methods[m][idx]
                        sign = not k and s in ("SUT","SSS")
                        wrong = strong[idx] & (abs(now)>5) & (now*y[idx]<0)
                        yield dict(start=day,station=s,method=m,field=field,n=n,supported=detail["covered"],
                                   rmse=float(np.sqrt(x["sse"]/n)),strong=int(strong[idx].sum()) if sign else None,
                                   opposed=int(wrong.sum()) if sign else None,period=period,bias=x["bias"])


def pooled(all_scores):
    for name,days in PERIODS.items():
        groups = defaultdict(list)
        for r in all_scores:
            if r["start"] in days and r["supported"]:
                groups[r["station"],r["field"],r["method"]].append(r)
        for (s,k,m),group in sorted(groups.items()):
            n = sum(r["n"] for r in group)
            value = (sum(r["n"]*r["rmse"]**2 for r in group)/n)**.5
            sign = group[0]["strong"] is not None
            diffs = {}
            for method in BASE:
                teams = groups[s,k,method]
                assert [(a["start"],a["n"]) for a in teams]==[(b["start"],b["n"]) for b in group]
                other = (sum(r["n"]*r["rmse"]**2 for r in teams)/n)**.5
                diffs["relative_to_"+method] = 100*(value/other-1)
            yield dict(period=name,station=s,field=k,method=m,
                       starts=" ".join(r["start"] for r in group),n=n,rmse=value,
                       strong=sum(r["strong"] for r in group) if sign else None,
                       opposed=sum(r["opposed"] for r in group) if sign else None,**diffs)


def decisions(all_scores,overall):
    values = {(r["start"],r["station"],r["field"],r["method"]):r for r in all_scores if r["supported"]}
    groups = {(r["period"],r["station"],r["field"],r["method"]):r for r in overall}
    answers = {}
    for period in ("additional_later","all_later"):
        answers[period] = {}
        for m in SCHEMES:
            rules = {}
            for s in ("SUT","MIR"):
                for day in PERIODS[period]:
                    team = values.get((day,s,"discharge",m))
                    prior = values.get((day,s,"discharge","base"))
                    rules[day+"_"+s] = None if not team else team["rmse"]<prior["rmse"]
                rules[s+"_dsm"] = groups[period,s,"discharge",m]["relative_to_dsm"]<0
            rules["opposed"] = groups[period,"SUT","discharge",m]["opposed"] < groups[period,"SUT","discharge","base"]["opposed"]
            for s in ("SSS","RYF","SGG","GES"):
                for k in ("discharge","stage"):
                    item = groups.get((period,s,k,m))
                    rules[s+"_"+k] = None if not item else item["relative_to_base"]<=0.
            answers[period][m] = dict(checks=rules,passed=all(rules.values()))
    return answers


def main(out,source):
    old = earlier()
    new = list(added(out,source))
    prior_columns = list(old[0])
    union = old+[{k:r[k] for k in prior_columns} for r in new if r["period"]=="all"]
    unique = {(r["start"],r["station"],r["field"],r["method"]) for r in union}
    assert len(unique)==len(union) and not any(r["start"]=="09-18" for r in union)
    for day,s,k,m in unique:
        assert all((day,s,k,t) in unique for t in (*BASE,*SCHEMES))
    overall = list(pooled(union))
    summary = decisions(union,overall)
    write(out/"added.csv",new)
    write(out/"pooled.csv",overall)
    (out/"decision.json").write_text(json.dumps(summary,indent=2,allow_nan=False)+"\n")


if __name__=="__main__":
    main(*(Path(p) for p in sys.argv[1:]))
