"""Pre-screen every private replay, preserve denominators and retain all monitored tradeoffs."""
from pathlib import Path
from unittest.mock import patch
import json
import sys

import numpy as np

from common_grade import detail, obs
from common_water import STATIONS
from control import CASES, DAYS, digest
from gate_check import write
from island_mesh import OPTIONS
from pressure_terms import resolve
import grade_transfer as previous


PERIODS = {"prior":DAYS[:2],"later":DAYS[2:],"six":DAYS}
FIELDS = ("discharge","stage")
TIDE = {"SGG","RYF","SUT","SSS","MIR"}
FOLDER = Path(__file__).resolve().parent


def read(path):
    return json.loads(path.read_bytes())


def preflight(folder, reference, spur, out):
    book = {}
    for d in DAYS:
        cases = {}
        for k in (*OPTIONS,"alternate"):
            path = folder/(d+"-"+k+".json")
            item = read(path)
            assert item["water"]==CASES[d]["water_sha256"]
            if k!="alternate":
                assert item["day"]==d and item["mode"]==k
            if item.get("solver",True):
                assert item["projection"]==digest(path.with_suffix(".npz"))
            cases[k] = item
        controls = cases["alternate"]
        assert controls["balances"]
        for method,where in (("base",reference),("dsm",reference),("mapped",spur)):
            assert controls[method]==digest(where/(d+".npz"))
            assert controls[method]==read(where/"receipt.json")[d]["predictions"]
        book[d] = cases
    allowed,rejected = [],{}
    for m in OPTIONS:
        blocked = []
        for d in DAYS:
            for k in dict.fromkeys((m,"paired" if m in ("paired","coupled") else "plain")):
                item = book[d][k]
                if not item["solver"] or not item["balances"]:
                    blocked.append([d,k])
        if blocked:
            rejected[m] = blocked
        else:
            allowed.append(m)
    result = dict(details=book,allowed=allowed,withheld=rejected)
    out.mkdir(mode=0o700)
    with (out/"receipt.json").open("x") as f:
        json.dump(result,f,indent=2,allow_nan=False)
        f.write("\n")
    return allowed


def values(day,folder,reference,spur,allowed):
    original = {}
    with np.load(reference/(day+".npz"),allow_pickle=False) as saved:
        t = saved["t"]
        original.update({k:saved[k] for k in ("base","dsm")})
    with np.load(spur/(day+".npz"),allow_pickle=False) as old:
        np.testing.assert_array_equal(t,old["t"])
        original["mapped"] = old["mapped"]
    secondary = {}
    i = list(STATIONS).index("SGG")
    with np.load(folder/(day+"-alternate.npz"),allow_pickle=False) as alternate:
        np.testing.assert_array_equal(t,alternate["t"])
        for k in original:
            secondary[k] = original[k].copy()
            secondary[k][:,i] = alternate[k]
    for k in allowed:
        with np.load(folder/(day+"-"+k+".npz"),allow_pickle=False) as trial:
            np.testing.assert_array_equal(t,trial["t"])
            original[k] = trial["values"]
            secondary[k] = original[k].copy()
            secondary[k][:,i] = trial["usgs"]
    return t,original,secondary


def grade(private,lab,reference,spur,folder,out):
    allowed = preflight(folder,reference,spur,out)
    rows,bands = [],[]
    for day in DAYS:
        t,baseline,alternate = values(day,folder,reference,spur,allowed)
        truth,flags = obs(day,t,private,lab)
        for version,models in (("cdec",baseline),("usgs",alternate)):
            support = {}
            for row in detail(day,models,truth,flags):
                site,field = row["station"],row["field"]
                if version=="usgs" and site!="SGG":
                    continue
                if row["period"]=="all":
                    support[site,field] = row["supported"]
                rows.append(dict(location=version,**row))
            for (site,field),ok in sorted(support.items()):
                if site not in TIDE or not ok:
                    continue
                i = list(STATIONS).index(site)
                j = FIELDS.index(field)
                y = truth[site][:,j]
                keep = np.isfinite(y)
                for method,series in models.items():
                    terms = resolve(t[keep],y[keep],series[keep,i,j],j==1)
                    bands.append(dict(location=version,start=day,station=site,field=field,method=method,**terms))
    pooled = []
    with patch.object(previous,"PERIODS",PERIODS):
        for v in ("cdec","usgs"):
            group = [r for r in rows if r["period"]=="all" and r["location"]==v]
            pooled.extend(dict(location=v,**r) for r in previous.pooled(group))
    # Confirm that the published native and same-file scores still match the paired samples.
    prior = {(r["period"],r["station"],r["field"],r["method"]):r for r in
             previous.rows(FOLDER.parent/"prospect_spur_20261231/pooled.csv")}
    for row in pooled:
        if row["location"]!="cdec" or row["period"]=="six" or row["method"] not in ("base","dsm","mapped"):
            continue
        interval = "all_later" if row["period"]=="later" else "prior"
        old = prior[interval,row["station"],row["field"],row["method"]]
        assert row["n"]==int(old["n"])
        np.testing.assert_allclose(row["rmse"],float(old["rmse"]),atol=1.e-10,rtol=1.e-11)
    decision = review(allowed,rows,bands,pooled)
    for key,items in (("stations",rows),("tides",bands),("pooled",pooled)):
        write(out/(key+".csv"),items)
    (out/"decision.json").write_text(json.dumps(decision,indent=2,allow_nan=False)+"\n")


def review(allowed,rows,bands,pooled):
    scores = {(r["location"],r["station"],r["field"],r["period"],r["method"]):r for r in pooled}
    starts = {(r["location"],r["station"],r["start"],r["method"]):r["rmse"]
              for r in rows if r["supported"] and r["period"]=="all" and r["field"]=="discharge"}

    def tide(station,days,m):
        records = [r for r in bands if r["station"]==station and r["location"]=="cdec" and
                   r["field"]=="discharge" and r["method"]==m and r["start"] in days]
        assert records and all(r["model_late_hours"] is not None for r in records)
        return (float(np.mean([abs(r["measured_twice_daily"]-r["model_twice_daily"]) for r in records])),
                float(np.mean([abs(r["model_late_hours"]) for r in records])))

    verdict = {}
    for m in allowed:
        if m in ("plain","paired"):
            continue
        split = "paired" if m=="coupled" else "plain"
        controls = (split,"base","dsm")+(("mapped",) if m=="coupled" else ())
        intervals = ("later",) if m=="coupled" else ("prior","later")
        days = tuple(d for period in intervals for d in PERIODS[period])
        local,joint,guards = {},{},{}
        for v in ("cdec","usgs"):
            eligible = [d for d in days if (v,"SGG",d,m) in starts]
            count = sum(starts[v,"SGG",d,m]<starts[v,"SGG",d,split] for d in eligible)
            local[v+"_four_windows"] = count>=4
        local["amplitude"] = tide("SGG",days,m)[0]<tide("SGG",days,split)[0]
        for p in intervals:
            for v in ("cdec","usgs"):
                k = (v,"SGG","discharge",p)
                for s in controls:
                    local["_".join((p,v,s))] = scores[k+(m,)]["rmse"]<scores[k+(s,)]["rmse"]
                k = (v,"SGG","stage",p)
                guards[p+"_"+v+"_level"] = scores[k+(m,)]["rmse"]<=scores[k+(split,)]["rmse"]
            k = ("cdec","RYF","discharge",p)
            joint[p+"_Ryer"] = scores[k+(m,)]["rmse"]<scores[k+(split,)]["rmse"]
            joint[p+"_phase"] = tide("RYF",PERIODS[p],m)[1]<tide("RYF",PERIODS[p],split)[1]
            for s in ("RYF","SUT","SSS","MIR"):
                field = "stage" if s=="RYF" else "discharge"
                k = ("cdec",s,field,p)
                a,b = scores.get(k+(m,)),scores.get(k+(split,))
                guards[p+"_"+s+"_"+field] = None if not a or not b else a["rmse"]<=b["rmse"]
                if s in ("SUT","SSS"):
                    guards[p+"_"+s+"_sign"] = None if not a or not b else a["opposed"]<=b["opposed"]
        verdict[m] = dict(shag=local,ryer=joint,guard=guards,local=all(local.values()),
                          joint=all(local.values()) and all(joint.values()),
                          protected=all([*local.values(),*joint.values(),*guards.values()]))
    return verdict


if __name__=="__main__":
    grade(*(Path(p) for p in sys.argv[1:]))
