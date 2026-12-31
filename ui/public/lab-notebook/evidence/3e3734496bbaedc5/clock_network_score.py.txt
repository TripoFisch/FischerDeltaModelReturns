"""After the routed lock, compare observed levels, flow and salt on identical masks."""
from __future__ import annotations

import argparse
from collections import Counter
from pathlib import Path

import numpy as np

from clock_network import BOUNDARY, METHODS, sf
from ec_score import group, score_pair
from network_check import HERE as WIDE, field, row, store_csv, tally


def paired(base,inputs,network,previous,stage,gate,expected):
    root=base/"route"
    route=root/"routed.json"
    sf.require(sf.digest(route)==expected,"routed lock")
    lock=sf.read(route)
    proof=sf.read(WIDE/"field.json")
    sf.require(sf.digest(WIDE/"field.json")==sf.digest(network/"field.json"),"station map changed")
    stages,scalar=[],[]
    closure=[]
    for case in sf.CASES:
        records=lock["records"][case]
        sf.require(records["source"]==BOUNDARY,"forcing receipt")
        observed,_=field(previous,stage,gate,network,case,proof)
        spec=sf.read(sf.checked(inputs,case,"-warm.json"))
        file=sf.checked(inputs,case,"-truth.npz")
        sf.require(sf.digest(file)==spec["truth"] and records["stations"]==spec["names"],"targets")
        times=np.arange(spec["origin"]+900,spec["end"]+1,900)
        with np.load(file,allow_pickle=False) as truth:
            t=truth["time"]
            at=np.searchsorted(t,times)
            np.testing.assert_array_equal(t[at],times)
            ec=truth["values"][at]
        held=records["runs"]["tide"]["held"]
        sf.require(len(held)==8 and ec.shape==(len(times),len(records["stations"])),"held sensors")
        arms={}
        for key in METHODS:
            detail=records["runs"][key]
            path=root/case/detail["file"]
            sf.require(sf.digest(path)==detail["sha256"],"output digest")
            with np.load(path,allow_pickle=False) as src:
                arms[key]=dict(src)
            np.testing.assert_array_equal(arms[key]["time"],times)
            water=detail["continuity"]["candidate"]
            salt=abs(detail["transport"]["budget"]["unaccounted_over_mass"])
            sf.require(water<1.e-6 and salt<1.e-6,"budget")
            closure.append(dict(case=case,method=key,volume=water,ec=salt,
                           same=detail["hydraulic"]==records["runs"]["tide"]["hydraulic"],
                           **detail["change"]))
        old=arms["tide"]
        for key in METHODS[1:]:
            new=arms[key]
            for code,y in observed.items():
                m=row(case,code,y,{code+"_control":old[code],code+"_direct":new[code]})
                stages.append(dict(method=key,**m))
            for j,site in enumerate(records["stations"]):
                rec=score_pair(case,site,site in held,old["ec"][:,j],new["ec"][:,j],ec[:,j])
                scalar.append(dict(method=key,**rec))
    return stages,scalar,closure


def review(stages,scalar,name):
    water=[r for r in stages if r["method"]==name and r["qualified"]]
    ec=[r for r in scalar if r["method"]==name and r["supported"]]
    levels=[r for r in water if r["site"]!="flow"]
    flow=[r for r in water if r["site"]=="flow"]
    held=[r for r in ec if r["held"]]
    stats=dict(stage=tally(levels),flow=tally(flow),ec=group(ec),held=group(held))
    by_start={}
    for key in sf.CASES:
        by_start[key]=dict(stage=tally([r for r in levels if r["case"]==key]),
                     flow=tally([r for r in flow if r["case"]==key]),
                     ec=group([r for r in ec if r["case"]==key]),
                     held=group([r for r in held if r["case"]==key]))
    repeated={}
    for label,records in (("water",water),("ec",ec)):
        harm=Counter(r["site"] for r in records if r["direct"]>1.05*r["control"])
        repeated[label]={s:n for s,n in harm.items() if n>=2}
    sf.require(stats["stage"]["n"]>=90 and stats["flow"]["n"]==6 and stats["held"]["pairs"]>=40,
               "station support")
    checks=dict(transfer=name in ("level","changes"),
                stage=stats["stage"]["direct"]<=stats["stage"]["control"],
                downstream=all(stats[k]["direct"]<=1.01*stats[k]["control"] for k in ("flow","ec","held")),
                repeated=not any(repeated.values()))
    return dict(summary=stats,by_start=by_start,large_repeated=repeated,checks=checks,passes=all(checks.values()))


def score(base,inputs,network,previous,stage,gate,expected):
    stages,ec,closure=paired(base,inputs,network,previous,stage,gate,expected)
    out={k:review(stages,ec,k) for k in METHODS[1:]}
    dest=base/"route/results"
    dest.mkdir()
    store_csv(dest/"water.csv",stages)
    store_csv(dest/"conductivity.csv",ec)
    sf.write(dest/"network-screen.json",dict(routed=expected,methods=out,closure=closure,
             measurements=sf.digest(WIDE/"field.json"),
             water=sf.digest(dest/"water.csv"),ec=sf.digest(dest/"conductivity.csv")))
    print({k:r["checks"] for k,r in out.items()})


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    for item in ("base","inputs","network","previous","stage","gate"):
        p.add_argument(item,type=Path)
    p.add_argument("expected")
    score(**vars(p.parse_args()))
