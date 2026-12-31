"""Use the previous station definitions and blinded clocks with a new geometry only."""
import csv
import json
from pathlib import Path
import shutil
import sys
from unittest.mock import patch

from control import DAYS,digest
from gate_check import write
import island_grade
from section_run import CONFIG,METHODS,NETWORK
from tradeoffs import main as margins

STORED = ("plain","paired","alternate")


def read(path):
    return json.loads(path.read_bytes())


def rows(path):
    with path.open() as stream:
        return list(csv.DictReader(stream))


def reproduce(raw,source):
    old = read(NETWORK/"receipt.json")["details"]
    for name in CONFIG:
        folder = raw/name
        for day in DAYS:
            for method in METHODS:
                path = folder/(day+"-"+method+".json")
                r = read(path)
                assert r["day"]==day and r["mode"]==method
                if r["solver"]:
                    assert digest(path.with_suffix(".npz"))==r["projection"]
            for control in STORED:
                stem = day+"-"+control
                record = source/(stem+".json")
                assert read(record)==old[day][control]
                for path in (record,record.with_suffix(".npz")):
                    target = folder/path.name
                    if not target.exists():
                        shutil.copyfile(path,target)
                    assert digest(target)==digest(path)


def omit(folder):
    scores = {(r["location"],r["station"],r["start"],r["method"]):r
              for r in rows(folder/"stations.csv") if r["supported"]=="True" and
              r["field"]=="discharge" and r["period"]=="all"}
    for method in METHODS:
        for v,s in (("cdec","SGG"),("usgs","SGG"),("cdec","RYF")):
            control = "paired" if method=="coupled" else "plain"
            available = [d for d in DAYS if (method!="coupled" or d in DAYS[2:]) and (v,s,d,method) in scores]
            for dropped in available:
                days = [d for d in available if d!=dropped]
                def error(name):
                    values = [scores[v,s,d,name] for d in days]
                    n = sum(int(r["n"]) for r in values)
                    return n,(sum(int(r["n"])*float(r["rmse"])**2 for r in values)/n)**.5
                n,current = error(method)
                count,prior = error(control)
                assert n==count
                yield dict(method=method,location=v,site=s,excluded=dropped,n=n,
                           trial=current,control=prior,better=current<prior)


def compare(out):
    files = {k:out/k/"pooled.csv" for k in CONFIG}
    files["donor"] = NETWORK/"pooled.csv"
    data = {name:{(r["location"],r["station"],r["field"],r["period"],r["method"]):r
                  for r in rows(path)} for name,path in files.items()}
    for scheme,baseline in (("mesh","donor"),("distributed","mesh"),("equivalent","donor"),
                            ("distributed","equivalent")):
        for key,values in data[scheme].items():
            if key[-1] not in METHODS:
                continue
            left = data[baseline].get(key)
            if left is None:
                continue
            assert values["n"]==left["n"] and values["starts"]==left["starts"]
            yield dict(variant=scheme,reference=baseline,location=key[0],site=key[1],field=key[2],
                       period=key[3],method=key[4],n=values["n"],trial=values["rmse"],other=left["rmse"],
                       delta=float(values["rmse"])-float(left["rmse"]))


def conclusion(raw,out):
    decision = {}
    shape = read(raw/"eligible.json")["passed"]
    for m in METHODS:
        checks = {}
        for name in ("distributed","equivalent"):
            results = read(out/name/"decision.json")
            leave = [r for r in rows(out/name/"omitted.csv") if r["method"]==m]
            enough = 12 if m=="coupled" else 16
            checks[name+"_geometry"] = shape[name]
            checks[name+"_complete"] = m in results
            checks[name+"_stable"] = len(leave)==enough and all(r["better"]=="True" for r in leave)
            for k in ("local","joint","protected"):
                checks[name+"_"+k] = results.get(m,{}).get(k,False)
        decision[m] = dict(checks=checks,passed=all(checks.values()))
    return decision


def main(private,lab,reference,spur,source,raw,out):
    reproduce(raw,source)
    out.mkdir(mode=0o700)
    for name in CONFIG:
        folder = out/name
        with patch.object(island_grade,"OPTIONS",("plain","paired",*METHODS)):
            island_grade.grade(private,lab,reference,spur,raw/name,folder)
        margins(folder)
        cases = list(omit(folder))
        if cases:
            write(folder/"omitted.csv",cases)
    write(out/"mesh.csv",list(compare(out)))
    (out/"decision.json").write_text(json.dumps(conclusion(raw,out),indent=2)+"\n")


if __name__=="__main__":
    main(*(Path(p) for p in sys.argv[1:]))
