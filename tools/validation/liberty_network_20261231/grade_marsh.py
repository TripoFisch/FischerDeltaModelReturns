"""Lock all trajectories, then score matched dates, station clocks and crest periods."""
from pathlib import Path
from unittest.mock import patch
import json
import shutil
import sys
import math

from control import DAYS,digest
from gate_check import write
from grade_sections import STORED,rows
from high_stage import high_scores
import island_grade
from marsh_flow import PARTS,VARIANTS,METHODS,SECTIONS,POOLS,SOURCE,read
from tradeoffs import summarize,comparisons


EXISTING = (*STORED,"stair")
OPTIONS = ("plain","paired","stair",*METHODS)
KEYS = (("cdec","SGG"),("usgs","SGG"),("cdec","RYF"))


def cases():
    for a in PARTS:
        for b in VARIANTS:
            yield a,b,a+"-"+b


def check_flux(storage):
    assert storage["source"]==SOURCE
    a,b = [storage[k] for k in POOLS]
    assert a["initial_m"]==b["initial_m"]
    for term in (a,b):
        assert term["low_m"]<=term["initial_m"]<=term["high_m"]
        flow = 0.
        for key in ("external","transfer"):
            c = term[key]
            assert min(c["inward_m3"],c["outward_m3"])>=0.
            assert min(c["coefficient_in"],c["coefficient_out"])>0.
            flow += c["inward_m3"]-c["outward_m3"]
        assert math.isclose(flow,term["net_in_m3"],abs_tol=.001)
        assert math.isclose(term["end_m3"]-term["start_m3"]-flow,term["residual_m3"],abs_tol=.001)
    for k in ("inward","outward"):
        other = "outward" if k=="inward" else "inward"
        assert abs(a["transfer"][k+"_m3"]-b["transfer"][other+"_m3"])<.0001*21*86400.


def screen(raw,old):
    valid = read(SECTIONS/"eligible.json")["passed"]
    invariant = {}
    for part,variant,key in cases():
        assert valid[variant]
        source,folder = old/variant,raw/key
        seal = read(SECTIONS/variant/"receipt.json")
        assert set(seal["allowed"])==set(OPTIONS)
        for day in DAYS:
            for method in METHODS:
                previous = seal["details"][day][method]
                assert digest(source/(day+"-"+method+".npz"))==previous["projection"]
                r = read(folder/(day+"-"+method+".json"))
                assert r["day"]==day and r["mode"]==method
                if not r["solver"]:
                    assert "failure" in r
                    continue
                assert digest(folder/(day+"-"+method+".npz"))==r["projection"]
                storage = r["storage"]
                assert storage["partition"]==part and storage["variant"]==variant
                check_flux(storage)
                for name in POOLS:
                    for term in ("external","transfer"):
                        link = storage[name][term]
                        coeffs = link["coefficient_in"],link["coefficient_out"]
                        assert invariant.setdefault((name,term),coeffs)==coeffs
            for method in EXISTING:
                name = day+"-"+method
                record = source/(name+".json")
                assert read(record)==seal["details"][day][method]
                for path in (record,record.with_suffix(".npz")):
                    target = folder/path.name
                    if not target.exists():
                        shutil.copyfile(path,target)
                    assert digest(target)==digest(path)


def deletion(control,trial,m):
    maps = [{(r["location"],r["station"],r["start"]):r for r in rows(folder/"stations.csv")
             if r["supported"]=="True" and r["field"]=="discharge" and r["period"]=="all" and
             r["method"]==m} for folder in (control,trial)]
    assert maps[0].keys()==maps[1].keys()
    for loc,site in KEYS:
        days = DAYS[2:] if m=="coupled" else DAYS
        days = [d for d in days if (loc,site,d) in maps[0]]
        for drop in days:
            picked = [(loc,site,d) for d in days if d!=drop]
            if not picked:
                continue
            assert all(maps[0][k]["n"]==maps[1][k]["n"] for k in picked)
            n = sum(int(maps[0][k]["n"]) for k in picked)
            rms = [math.sqrt(sum(int(p[k]["n"])*float(p[k]["rmse"])**2 for k in picked)/n)
                   for p in maps]
            yield dict(method=m,location=loc,site=site,excluded=drop,n=n,
                       original=rms[0],trial=rms[1],better=rms[1]<rms[0])


def compare(control,trial,m):
    tables = [{(r["period"],r["location"],r["station"],r["field"]):r
               for r in rows(f/"pooled.csv") if r["method"]==m} for f in (control,trial)]
    assert tables[0].keys()==tables[1].keys()
    for key,a in tables[0].items():
        b = tables[1][key]
        assert a["starts"]==b["starts"] and a["n"]==b["n"] and a["strong"]==b["strong"]
        yield dict(method=m,period=key[0],location=key[1],site=key[2],field=key[3],n=int(a["n"]),
                   original=float(a["rmse"]),trial=float(b["rmse"]),
                   increase=float(b["rmse"])-float(a["rmse"]),
                   extra_opposed=int(b["opposed"])-int(a["opposed"]) if a["opposed"] else None)


def tide(control,trial,m):
    data = [rows(f/"tides.csv") for f in (control,trial)]
    for period in ("prior","later"):
        for loc,site in KEYS:
            days = island_grade.PERIODS[period]
            scores = [{r["start"]:r for r in readings if r["field"]=="discharge" and r["station"]==site
                       and r["location"]==loc and r["method"]==m and r["start"] in days}
                      for readings in data]
            assert scores[0].keys()==scores[1].keys()
            if not scores[0]:
                continue
            def mean(p,key):
                return sum(key(v) for v in p.values())/len(p)
            amp = [mean(s,lambda r:abs(float(r["measured_twice_daily"])-float(r["model_twice_daily"])))
                   for s in scores]
            lag = [mean(s,lambda r:60.*abs(float(r["model_late_hours"]))) for s in scores]
            yield dict(method=m,period=period,location=loc,site=site,starts=len(scores[0]),
                       amplitude_old=amp[0],amplitude=amp[1],phase_old_min=lag[0],phase_min=lag[1])


def high(control,trial,m):
    data = [rows(f/"high.csv") for f in (control,trial)]
    for site in ("MIR","SUT"):
        scores = [{r["day"]:r for r in readings if r["site"]==site and r["method"]==m and r["day"] in DAYS[2:]}
                  for readings in data]
        assert scores[0].keys()==scores[1].keys()
        assert all(scores[0][d]["n"]==scores[1][d]["n"] for d in scores[0])
        n = sum(int(r["n"]) for r in scores[0].values())
        if n:
            a,b = [math.sqrt(sum(float(r["sse"]) for r in s.values())/n) for s in scores]
            yield dict(method=m,site=site,n=n,original=a,trial=b,increase=b-a)


def summarize_case(control,folder,m):
    evidence = read(folder/"decision.json")
    if m not in evidence:
        return dict(eligible=False,passed=False)
    checks = {k:evidence[m][k] for k in ("local","joint","protected")}
    tests = list(deletion(control,folder,m))
    checks["leave_one_out"] = len(tests)==(12 if m=="coupled" else 16) and all(t["better"] for t in tests)
    table = {(r["period"],r["location"],r["site"],r["field"]):r for r in compare(control,folder,m)}
    waves = {(r["period"],r["location"],r["site"]):r for r in tide(control,folder,m)}
    for p in (("later",) if m=="coupled" else ("prior","later")):
        for loc,s in KEYS:
            name = "_".join((p,loc,s))
            checks[name+"_flow"] = table[p,loc,s,"discharge"]["increase"]<0.
            checks[name+"_stage"] = table[p,loc,s,"stage"]["increase"]<=0.
            band = waves[p,loc,s]
            if s=="SGG":
                checks[name+"_amplitude"] = band["amplitude"]<=band["amplitude_old"]
            else:
                checks[name+"_phase"] = band["phase_min"]<=band["phase_old_min"]
        for s in ("SUT","SSS","MIR"):
            r = table.get((p,"cdec",s,"discharge"))
            checks[p+"_"+s+"_discharge"] = r is not None and r["increase"]<=0.
            if s in ("SUT","SSS"):
                checks[p+"_"+s+"_sign"] = r is not None and r["extra_opposed"]<=0
    for r in high(control,folder,m):
        checks["high_"+r["site"]] = r["increase"]<=0.
    return dict(eligible=True,checks=checks,passed=all(checks.values()))


def combine(out):
    items = {}
    for part,variant,key in cases():
        items[key] = {m:summarize_case(SECTIONS/variant,out/key,m) for m in METHODS}
    leads = {a:{m:all(items[a+"-"+b][m]["passed"] for b in VARIANTS)
                for m in METHODS} for a in PARTS}
    return dict(details=items,robust=leads)


SCORES = dict(deletions=deletion,deltas=compare,amplitude=tide,crest=high)


def main(private,lab,reference,spur,old,raw,out):
    screen(raw,old)
    out.mkdir(mode=0o700)
    for part,variant,key in cases():
        folder = out/key
        with patch.object(island_grade,"OPTIONS",OPTIONS):
            island_grade.grade(private,lab,reference,spur,raw/key,folder)
        high_scores(raw/key,reference,spur,private,lab,folder)
        evidence = read(folder/"decision.json")
        summary = list(summarize(list(comparisons(rows(folder/"pooled.csv")))))
        write(folder/"network.csv",summary)
        for table,operation in SCORES.items():
            report = [r for m in METHODS if m in evidence for r in operation(SECTIONS/variant,folder,m)]
            if report:
                write(folder/(table+".csv"),report)
    book = combine(out)
    (out/"decision.json").write_text(json.dumps(book,indent=2,allow_nan=False)+"\n")
    print(book["robust"])


if __name__=="__main__":
    main(*(Path(p) for p in sys.argv[1:]))
