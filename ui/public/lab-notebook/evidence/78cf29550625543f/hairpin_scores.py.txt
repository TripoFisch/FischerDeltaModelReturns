"""Apply the original western gauge and regional guardrails without retiming or fitting."""
from unittest.mock import patch
import sys
import numpy as np

import western_score as ws
import western_contrast as wc
import combination_scores as broad
import pressure_results as pr
import path_score
from hairpin_cases import ARMS,READ,SCREEN,TRANSFER,load
from marsh import CASES,HERE,MC,save,sha
from western_freeze import WORK,POSITIONS,SITES
from fetch_western_holdout import verify
from pressure_all import primary

EPS=1.e-8


def per_case(c,arms,logs):
    result={}
    x=path_score.load(c)
    for a in ("base",*arms):
        mon=pr.measured(c,a,x)
        assert mon["continuity"]<1.e-6 and mon["remainder"]<1.e-6 and mon["minimum"]>=0
        mon.pop("concentration")
        if a!="base":
            label=c+"-"+a
            r=load(READ/(label+".json"))
            assert r["western_hash"]==sha(WORK/(label+"-frozen.npz"))
            assert r["network_hash"]==sha(MC/(label+".npz"))
            assert r["inputs"]==sha(HERE/"hairpin-inputs.json")
            assert r["pressure"]==mon["record"]
            mon["receipt"]=r
        result[a]=mon
    _,ec,stage=ws.evaluate(c,logs)
    return dict(regional=result,ec=ec,stage=stage,contrast=wc.evaluate(c,logs))


def summary(rows,which,arm,pos):
    detail={}
    for c in which:
        a=rows[c]
        contrast=a["contrast"][pos]
        ec=a["ec"][pos]
        height=a["stage"][pos]
        row=detail[c]={}
        for mode in ("base",arm):
            def estimates(k,f="rmse"):
                return [ec[s][k]["whole"][mode][f] for s in SITES]
            def levels(k):
                return [abs(height[s]["E"][mode][k]) for s in SITES]
            assert min(height[s]["E"][mode]["n"] for s in SITES)>=400
            assert min(ec[s]["E"]["whole"][mode]["n"] for s in SITES)>=96
            points=estimates("E")
            same=contrast[mode]["event"]
            assert same["n"]==contrast["base"]["event"]["n"] and same["n"]>=96
            row[mode]=dict(station_A=points[0],station_B=points[1],ec=np.mean(points),
                  ec_minus=np.mean(estimates("E","minus_largest_rmse")),
                  ec_raw=np.mean(estimates("E_raw")),ec_hour=np.mean(estimates("H")),
                  stage=np.mean(levels("demeaned_ft")),lag=np.mean(levels("error_minutes")),
                  stage_A=levels("demeaned_ft")[0],stage_B=levels("demeaned_ft")[1],
                  contrast=same["rmse"],bias=same["difference"],tide=same["modeled"]["amplitude"],
                  true_tide=same["observed"]["amplitude"],
                  contrast_raw=contrast[mode]["unscreened"]["rmse"],
                  contrast_hour=contrast[mode]["hourly"]["rmse"],
                  contrast_narrow=contrast[mode]["narrow"]["rmse"])
    means={}
    for tag in ("base",arm):
        vals=[r[tag] for r in detail.values()]
        means[tag]={k:np.mean([v[k] for v in vals]) for k in vals[0]}
        without=[v[tag]["stage_"+s] for c,v in detail.items() for s in ("A","B")
                 if not (s=="B" and c=="nov02")]
        means[tag]["stage_without_step"]=np.mean(without)
    both=sum(all(pair[arm][k]<pair["base"][k]-EPS for k in ("ec","contrast"))
             for pair in detail.values())
    new,base=means[arm],means["base"]
    tests=dict(western=new["ec"]<base["ec"]-EPS,contrast=new["contrast"]<base["contrast"]-EPS,
               stage=new["stage"]<=base["stage"]+EPS,joint=both>=2*len(which)//3,
               no_gauge_penalty=all(new[k]<=1.05*base[k]+EPS for k in ("station_A","station_B")))
    return dict(periods=detail,means=means,joint_count=both,tests=tests,success=all(tests.values()),
           robust=all(new[k]<base[k]-EPS for k in ["ec_raw","ec_hour","ec_minus","contrast_raw","contrast_hour"]))


def evaluate(key,which,arms):
    assert arms
    logs=load(WORK/"verification.json")
    assert logs["frozen"]==verify()
    with (patch.object(ws,"ARMS",("base",*arms)),patch.object(wc,"ARMS",("base",*arms)),
          patch.object(ws,"CASES",which)):
        rows={c:per_case(c,arms,logs) for c in which}
        for name in ("regional","ec","stage","contrast"):
            save(key+"-"+name+".json",{c:x[name] for c,x in rows.items()})
        z={c:r["stage"] for c,r in rows.items()}
        hydro={p:ws.stage_only(z,p) for p in POSITIONS}
        bands=ws.bands({c:r["ec"] for c,r in rows.items()})
        water={a:primary([r["regional"] for r in rows.values()],a) for a in arms}
        save(key+"-checks.json",dict(stage=hydro,ec=bands,pressure=water))
        return rows,water


def pilot():
    rows,_=evaluate("hairpin-first",SCREEN,ARMS)
    out={}
    for a in ARMS:
        tests={p:summary(rows,SCREEN,a,p) for p in POSITIONS}
        r=out[a]=dict(initial=list(SCREEN),scope=tests,admitted=all(x["success"] for x in tests.values()))
        q=tests["agency"]
        print(a,r["admitted"],q["tests"],q["joint_count"],
              [round(q["means"][a][k]-q["means"]["base"][k],7) for k in ("ec","contrast","stage")])
    save("hairpin-admitted.json",out)


def final():
    fixed=load(HERE/"hairpin-admitted.json")
    arms=[a for a in ARMS if fixed[a]["admitted"]]
    rows,water=evaluate("hairpin-complete",CASES,arms)
    broad.summaries("hairpin",arms)
    health=load(HERE/"hairpin-summary.json")
    out={}
    for a in arms:
        tests={k:{p:summary(rows,cases,a,p) for p in POSITIONS}
               for k,cases in [("challenge",TRANSFER),("all",CASES)]}
        hydraulic=water[a]
        def error(mode,where):
            return hydraulic[mode]["detail"][where]["phase_error_min"]
        phase=all(error(a,key)<=error("base",key)+EPS for key in ("NSL","marsh_side"))
        cleared=all(x["success"] for section in tests.values() for x in section.values())
        sensitivity=all(x["robust"] for x in tests["all"].values())
        wider=health["checks"][a]["passed"]
        out[a]=dict(by_group=tests,pressure=phase,broad=wider,local=cleared,stable=sensitivity,
                    all_checks=phase and wider and cleared and sensitivity)
        print(a,"pressure",phase,"broad",wider,"western",cleared,"sensitivity",sensitivity)
    save("hairpin-decision.json",out)


if __name__=="__main__":
    assert sys.argv[1] in ("pilot","final")
    (pilot if sys.argv[1]=="pilot" else final)()
