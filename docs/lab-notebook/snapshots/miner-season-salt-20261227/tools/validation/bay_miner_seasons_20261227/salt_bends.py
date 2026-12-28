"""Keep every originally withheld gauge-day in the seasonal contest."""
from pathlib import Path
import json
import sys
import numpy as np

HERE=Path(__file__).resolve().parent
BASE=HERE.parent
sys.path.insert(0,str(BASE/"bay_seasons_20261227"))
import paired
from importlib.util import module_from_spec, spec_from_file_location
# The earlier fork study also uses a file called sensors.py.
spec=spec_from_file_location("seasonal_bend_sensors",HERE/"sensors.py")
sensors=module_from_spec(spec)
spec.loader.exec_module(sensors)
CASES,sha=sensors.CASES,sensors.sha

MODES=("control","miner5","miner10")
METHODS=("free","assimilated","candidate","changed_free","hold")


def report(case,mode):
    path=HERE/("seasonbend-"+case+"-"+mode+".json")
    out=paired.read(path)
    saved=BASE/"bay_seasons_20261227"/(case+".json")
    prior=paired.read(saved)
    files=[path.with_suffix(".npz"),saved,HERE/"trial.py",BASE/"assimilation/forecast_origin.py",
           BASE/"bay_slough_bends_20261227/bends.py",BASE/"bay_slough_bends_20261227/lines.json",
           BASE.parents[1]/"python/fdmr_plugins/dsm2/network.py",BASE/"bay_november_20261227/capture.py"]
    assert out["sources"]=={p.name:sha(p) for p in files}
    assert out["case"]==case and out["mode"]==mode
    assert out["origin"]==prior["origin"] and out["end"]==prior["end"]
    assert out["origin"]-out["first"]==7*86400 and out["minimum"]>0
    if mode=="control":
        assert out["water"]==prior["own_water_sha256"]
    else:
        assert out["water"]!=prior["own_water_sha256"]
        assert [int(c)for c,r in out["changes"].items() if r["enabled"]]==[388,389,390]
        assert out["trial"]["pairing"]["analysis_observation_cutoff"]==out["origin"]
        assert out["trial"]["pairing"]["identical_before_analysis"]
    return path,out,prior


def summary(rows):
    return paired.summary(rows,METHODS,sorted(set(r["gauge"] for r in rows)))


def evaluate():
    paths=[Path(__file__),Path(paired.__file__),HERE/"sensors.py"]
    result={}
    for mode in MODES[1:]:
        full=[]
        result[mode]=runs={}
        for case in CASES:
            p,out,prior=report(case,mode)
            paths.append(p)
            rows=paired.common(prior["control"]["rows"],out["trial"]["rows"],prior["hold"],out["origin"],same_flow=False)
            assert len(rows)==112 and all("hold" in r for r in rows)
            runs[case]=summary(rows)
            runs[case]["balance"]=paired.balance(out["trial"])
            full.extend(rows)
        runs["pooled"]=summary(full)
        alerts=[]
        for event,res in runs.items():
            checks={**res["sites"],**res["leads"],"all":res["all"]}
            for k,entry in checks.items():
                if entry["n"] and entry["candidate"]["mae"]>1.05*entry["assimilated"]["mae"]:
                    alerts.append([event,k,entry["n"],entry["assimilated"]["mae"],entry["candidate"]["mae"]])
        runs["alerts"]=alerts
    return dict(scores=result,hashes={p.name:sha(p)for p in paths})
