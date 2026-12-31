"""Transition from an inherited discharge schedule to a predetermined trailing mean."""
from pathlib import Path
from unittest.mock import patch
import json
import sys

import numpy as np

import route_replay
from route_replay import DAYS,MATCH,INPUT,LOCATIONS,CASES,control,read,digest,step_hash

HERE = Path(__file__).resolve().parent
ROUTES = HERE.parent/"freeport_routing_20261231"
WINDOW = {"week_half":(168,12),"week_day":(168,24),"ten_day":(240,24)}


def held(rates,index):
    assert 299<=index<len(rates)-1
    return float(np.mean(rates[index-299:index+1]))


def build(rates,index,mode):
    start,length = WINDOW[mode]
    target = held(rates,index)
    cutoff = index+12*start
    end = cutoff+12*length
    assert end<len(rates)
    result = rates.copy()
    weight = np.arange(1.,end-cutoff)/(end-cutoff)
    result[cutoff+1:end] += weight*(target-result[cutoff+1:end])
    result[end:] = target
    return result


def verify(rates,index,mode,actual):
    start,length = WINDOW[mode]
    n = len(rates)
    masked = rates.copy()
    masked[index+1:] = np.nan
    target = held(masked,index)
    t = np.arange(n)-index
    phase = np.clip((t-12*start)/(12.*length),0.,1.)
    expected = (1.-phase)*rates+phase*target
    np.testing.assert_array_equal(actual[phase==0.],rates[phase==0.])
    np.testing.assert_array_equal(actual[phase==1.],np.full((phase==1.).sum(),target))
    np.testing.assert_allclose(actual,expected,rtol=0.,atol=1.e-9)
    assert np.all(np.isfinite(actual)) and actual.min()>=0.


def synthetic():
    rate = np.arange(4800,dtype=float)
    idx = 599
    for mode,(a,b) in WINDOW.items():
        applied = build(rate,idx,mode)
        verify(rate,idx,mode,applied)
        assert applied[-1]==449.5
        half = idx+12*a+6*b
        assert applied[half]==.5*(449.5+rate[half])


def replace(net,run,op,clock,cut,chart,rate,mode):
    # Preserve the original no-change checks, then alter only the declared
    # Sacramento term in the node equation and its transport counterpart.
    previous,locked = route_replay_original(net,run,op,clock,cut,chart,rate,"original")
    j = chart["column"]
    input_rate = run.qext[:,j].copy()
    actual = build(input_rate,cut,mode)
    verify(input_rate,cut,mode,actual)
    np.testing.assert_array_equal(input_rate[cut:],previous)
    node = net.node_ids.index(330)
    water, = [s for ix,s in run.inflow if ix==node]
    start = cut+12*WINDOW[mode][0]
    old = np.array(water)
    water[start:] = (old[start:]+(actual[start+1:]-input_rate[start+1:])).tolist()
    run.qext[start+1:,j] = actual[start+1:]
    np.testing.assert_array_equal(water[:start],old[:start])
    np.testing.assert_allclose(np.asarray(water)-old,actual[1:]-input_rate[1:],atol=1.e-9,rtol=0.)
    return actual[cut:],locked


route_replay_original = route_replay.replace


def prior(earlier):
    controls = read(ROUTES/"receipt.json")
    assert controls["eligible"]
    for d in DAYS:
        old = controls["records"][d]["original"]
        path = earlier/(d+"-original.json")
        assert read(path)==old and old["completed"] and old["valid"]
        assert digest(path.with_suffix(".npz"))==old["prediction"]


def compare(results,old,raw,mode):
    series = results["requested"]
    rate = raw["raw"]
    np.testing.assert_array_equal(old["requested"],rate[300:])
    verify(rate,300,mode,np.r_[rate[:300],series])
    changed = np.flatnonzero(series!=old["requested"])
    unchanged = int(changed[0]-1) if len(changed) else len(series)-1
    assert unchanged>=12*WINDOW[mode][0]
    for name in ("gate","t"):
        np.testing.assert_array_equal(results[name],old[name])
    for name in (*LOCATIONS,"calibration"):
        np.testing.assert_array_equal(results[name][:unchanged//3],old[name][:unchanged//3])
    np.testing.assert_array_equal(results["weighted"][:unchanged],old["weighted"][:unchanged])
    return unchanged


def run(base,raw,earlier,out,spec):
    day,mode = spec.split(":")
    assert day in DAYS and mode in WINDOW
    out.mkdir(mode=0o700,exist_ok=True)
    file = out/(day+"-"+mode+".npz")
    card = file.with_suffix(".json")
    assert not card.exists() and not file.exists()
    original,old = control.saved(earlier,day+"-original")
    trace = dict(day=day,member=mode,water=CASES[day]["water_sha256"],
                 earlier=original["prediction"],completed=False,valid=False)
    try:
        with patch.object(route_replay,"replace",replace):
            results = route_replay.solve(base,raw,day,mode,trace)
    except (RuntimeError,ValueError) as exc:
        if not any(word in str(exc).lower() for word in ("converg","singular","step","dry")):
            raise
        trace.pop("ordered",None)
        trace.update(failure=str(exc),valid=False)
    else:
        trace["completed"] = True
        trace["valid"] = bool(trace["valid"])
        for k in (*MATCH,"unchanged"):
            assert trace[k]==original[k]
        with np.load(raw/(day+".npz"),allow_pickle=False) as supply:
            trace["same_steps"] = compare(results,old,supply,mode)
        assert trace["source"]==step_hash([results["requested"]])
        with file.open("xb") as f:
            np.savez_compressed(f,**results)
        trace["prediction"] = digest(file)
    with card.open("x") as f:
        json.dump(trace,f,indent=2,allow_nan=False)
        f.write("\n")
    print(spec,trace["completed"],trace["valid"],flush=True)


if __name__=="__main__":
    synthetic()
    prior(Path(sys.argv[3]))
    assert read(INPUT/"receipt.json")["inputs"]
    for spec in sys.argv[5:]:
        run(*(Path(x) for x in sys.argv[1:5]),spec)
