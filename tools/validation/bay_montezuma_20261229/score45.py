"""Check the registered 45 m island pilots, conditional admission and regional comparison."""
import json
import sys

import numpy as np

import additional_checks
from combination_scores import checks,summaries
from marsh import HERE,MC,CASES,clock,save,sha
from gate_clock import lag
from path_score import load
from pressure_results import PILOT,digest,measured
from water45 import PROFILES
import west_path


def audit(c,active):
    inputs=load(c)
    t,obs,reference,_=inputs
    data={}
    for arm in ("base",*active):
        p=measured(c,arm,inputs)
        p.pop("concentration")
        assert p["continuity"]<1.e-6
        if arm!="base":
            record=p["record"]
            assert record["prescribed_equal"] and record["grid"]==sha(HERE/"grid-narrow.json")
            assert record["minimum_island_ec"]>=0 and record["island"]["gross_fraction"]<1.e-6
            d=record["transfer"]
            assert abs(d["unaccounted"])<1.e-6*d["mass_start"]
        data[arm]=p
    original=json.loads((HERE/"western-time.json").read_bytes())["cases"][c]
    observed={}
    raw={}
    west_path.measured(c,t,"E",observed,raw)
    assert all(original["sha256"][k]==v for k,v in raw.items())
    observed["NSL"]=obs["NSL"]
    series={"hydro":reference["hydro"]}
    west_path.hydro(c,t,series["hydro"])
    for a in active:
        fn=MC/c/(c+"-"+a+"-monitor.npz")
        with np.load(fn) as src:
            x=src["stages"][2::3]
            np.testing.assert_array_equal(t,x[:,0])
            series[a]=dict(HUN=x[:,10],BDL=x[:,11],NSL=x[:,3])
    west={}
    for a,y in series.items():
        r=west[a]={}
        for name in ("HUN","BDL","NSL"):
            keep=np.isfinite(observed[name])
            mask=dict(n=keep.sum())
            if mask["n"]>=400:
                delta=y[name][keep]-observed[name][keep]
                mask.update(raw_ft=np.sqrt(np.mean(delta**2)),demeaned_ft=delta.std(),bias=delta.mean())
            r[name]=mask
        for u,v in (("HUN","BDL"),("BDL","NSL"),("HUN","NSL")):
            key=u+"_"+v
            use=np.isfinite(observed[u]+observed[v])
            d=r[key]=dict(n=use.sum())
            if use.sum()>=400:
                m=lag(t[use],observed[u][use],observed[v][use])["minutes"]
                q=lag(t[use],y[u][use],y[v][use])["minutes"]
                d.update(expected=m,modeled=q,relative_error=q-m)
                if a=="hydro":
                    original_result=original["E"]["differences"][key]
                    assert abs(q-m-original_result["added_miss_min"])<1.e-6
    return data,west


def main(full):
    if full:
        prior=json.loads((HERE/"grid45-admission.json").read_bytes())
        arms=[a for a in PROFILES if prior[a]["pass_screen"]]
        assert len(arms)>0
    else:
        arms=list(PROFILES)
    trial={}
    west={}
    for c in CASES if full else PILOT:
        active=list(PROFILES) if c in PILOT else arms
        trial[c],west[c]=audit(c,active)
    verdicts={a:digest(trial,a) for a in PROFILES}
    label="grid45" if full else "grid45-pilot"
    save(label+"-physical-cases.json",trial)
    save(label+"-western.json",west)
    print({a:v["pass_screen"] for a,v in verdicts.items()})
    if not full:
        save("grid45-admission.json",verdicts)
        return
    assert verdicts==prior
    summaries(label,arms)
    result=checks(label,arms)
    result["both_floors_clear"]=all(result.get(a,{}).get("broad_clear",False) for a in ("bank45","deep45"))
    save("grid45-decision.json",result)
    additional_checks.check(label,["base","rim","north",*arms])


if __name__=="__main__":
    assert sys.argv[1] in ("pilot","review")
    main(sys.argv[1]=="review")
