"""Replace only the Sacramento inflow after issue. Retain the archived operations."""
from pathlib import Path
from unittest.mock import patch
import json
import sys

import h5py
import numpy as np

import freeport as upstream
import risk_flow as control
from grade_free import extension
from risk_flow import DAYS,CASES,LOCATIONS,read,digest,step_hash
from short_cut import reduced

HERE = Path(__file__).resolve().parent
RISK = HERE.parent/"cross_channel_risk_20261231"
INPUT = HERE.parent/"freeport_forcing_20261231"
OPTIONS = ("hold","average","repeat")
MODES = ("original",*OPTIONS)
MATCH = ("initial","past_gate","other_series","preissue","preissue_gate","controls")


def source_only(rates,index,mode):
    assert 299<=index<len(rates)-1 and mode in OPTIONS
    past = rates[index-299:index+1]
    return np.r_[rates[:index+1],extension(past,len(rates)-1-index)[mode]]


def synthetic():
    rates = np.arange(3000.)
    start = 500
    masked = rates.copy()
    masked[start+1:] = np.nan
    for mode in OPTIONS:
        x = source_only(rates,start,mode)
        np.testing.assert_array_equal(x,source_only(masked,start,mode))
        np.testing.assert_array_equal(x[:start+1],rates[:start+1])
        if mode=="average":
            assert np.all(x[start+1:]==350.5)
        elif mode=="hold":
            assert np.all(x[start+1:]==500.)
        else:
            np.testing.assert_array_equal(x[501:801],x[801:1101])


def replace(net,run,op,clock,cut,chart,rate,mode):
    j = chart["column"]
    assert run.qext_names[j]=="sac" and "sac" not in op.controlled
    assert run.dt==300 and run.t0==clock[0] and run.steps==len(clock)-1
    ix = net.node_ids.index(330)
    water = [s for node,s in run.inflow if node==ix]
    assert len(water)==1 and len(water[0])==run.steps
    src = run.qext[:,j].copy()
    np.testing.assert_array_equal(rate,src[cut-300:])
    setting = src
    if mode!="original":
        setting = source_only(src,cut,mode)
        blank = src.copy()
        blank[cut+1:] = np.nan
        np.testing.assert_array_equal(setting,source_only(blank,cut,mode))
        assert np.isfinite(setting).all()
    # Each node sees the instantaneous source at the end of a step.
    # The independent transport accounting uses the time-weighted rates.
    before = np.asarray(water[0])
    other = [a for name,a in chart["external"][330] if name!="sac" and name not in op.controlled]
    rest = run.qext[1:,other].sum(axis=1)
    np.testing.assert_allclose(before,src[1:]+rest,atol=1.e-9,rtol=0.)
    if mode!="original":
        water[0][cut:] = (rest[cut:]+setting[cut+1:]).tolist()
        run.qext[cut+1:,j] = setting[cut+1:]
    np.testing.assert_array_equal(water[0][:cut],before[:cut])
    np.testing.assert_allclose(water[0],setting[1:]+rest,atol=1.e-9,rtol=0.)
    untouched = [rest,src[:cut+1],np.delete(run.qext,j,axis=1),
                 *(s for node,s in run.inflow if node!=ix),
                 *(a[-1] for a in run.params),*(a[-1] for a in run.stage)]
    return setting[cut:],step_hash(untouched)


def downstream_checks(net,water,p,clock,cut,chart):
    order = [net.channel_ids.index(ch) for ch in upstream.REACHES]
    q = water.flow[cut:,order].astype(float)
    vol = water.volume[cut:,order].astype(float)
    ext = water.qext[cut:].astype(float)
    levels = {ch:p.z[k][cut:].astype(float) for ch,k in zip(upstream.REACHES,order,strict=True)}
    checks,archive = upstream.account(net,chart,clock[cut:],q,vol,ext,levels)
    spill,stored,err,active = reduced(chart,net,q,vol,ext,levels)
    assert all(checks[k]==r for k,r in active.items())
    np.testing.assert_allclose(archive["storage"]-stored+archive["numerical"]-err,
                               -spill,rtol=0.,atol=1.e-9)
    passed = all(r["passed"] for k,r in checks.items() if k!="node703")
    passed &= checks["node703"]["absolute_m3"]<=.001
    return checks,bool(passed),archive

def solve(base,historic,day,mode,trace):
    reference = read(INPUT/"receipt.json")["inputs"][day]
    assert digest(historic/(day+".npz"))==reference["digest"]
    with np.load(historic/(day+".npz"),allow_pickle=False) as f:
        rate = f["raw"]
    old_config = control.configure
    old_project = control.project
    outputs = {}

    def prepare(net,run,op,specs,**kwargs):
        old_config(net,run,op,specs,**dict(kwargs,member="original"))
        with h5py.File(kwargs["tf"],"r") as h:
            chart = upstream.graph(net,h)
        assert json.loads(json.dumps(chart))==reference["graph"]
        clock = kwargs["clock"]
        cut = int(np.searchsorted(clock,kwargs["issue"]))
        assert clock[cut]==kwargs["issue"]
        series,locked = replace(net,run,op,clock,cut,chart,rate,mode)
        trace["unchanged"] = locked
        trace["source"] = step_hash([series])
        outputs.update(chart=chart,clock=clock,cut=cut,series=series)

    def collect(*args):
        product = old_project(*args)
        net,run,w,p = product[:4]
        chart,clock,cut = outputs["chart"],outputs["clock"],outputs["cut"]
        series = outputs["series"]
        np.testing.assert_array_equal(run.qext[cut:,chart["column"]],series)
        checks,valid,archive = downstream_checks(net,w,p,clock,cut,chart)
        trace["upstream"] = checks
        trace["supply_balanced"] = valid
        trace["source_mean"] = float(series[1:].mean())
        trace["source_interval"] = float(archive["boundary"].mean())
        outputs.update(account=archive)
        return product

    with patch.object(control,"configure",prepare),patch.object(control,"project",collect):
        member = "original" if mode=="original" else "hold"
        result = control.solve(base,day,"base",member,trace)
    terms = outputs["account"]
    meter_index = list(control.STATIONS).index("FPT")
    np.testing.assert_array_equal(result["midpoint"][:,meter_index,0],terms["meter"][2::3])
    trace["valid"] &= trace["supply_balanced"]
    result.update(requested=outputs["series"],weighted=terms["boundary"],
                  calibration=terms["location"][2::3])
    return result


def run(base,risk,historic,out,spec):
    day,mode = spec.split(":")
    assert day in DAYS and mode in MODES
    out.mkdir(mode=0o700,exist_ok=True)
    name = day+"-"+mode
    target,card = out/(name+".npz"),out/(name+".json")
    assert not target.exists() and not card.exists()
    previous,unchanged = control.saved(risk,day+"-base-original")
    assert previous["valid"] and previous["completed"]
    if mode!="original":
        for d in DAYS:
            record = read(out/(d+"-original.json"))
            assert record["valid"] and record["completed"]
    trace = dict(day=day,member=mode,water=CASES[day]["water_sha256"],
                 earlier=previous["prediction"],valid=False,completed=False)
    try:
        result = solve(base,historic,day,mode,trace)
    except (RuntimeError,ValueError) as err:
        if not any(word in str(err).lower() for word in ("converg","singular","step","dry")):
            raise
        trace.pop("ordered",None)
        trace.update(failure=str(err),valid=False)
    else:
        trace["completed"] = True
        trace["valid"] = bool(trace["valid"])
        for k in MATCH:
            assert previous[k]==trace[k]
        for k in ("t","gate"):
            np.testing.assert_array_equal(result[k],unchanged[k])
        if mode=="original":
            for k in (*LOCATIONS,"q"):
                np.testing.assert_array_equal(result[k],unchanged[k])
            assert json.loads(json.dumps(trace["checks"]))==previous["checks"]
            with np.load(historic/(day+".npz"),allow_pickle=False) as f:
                np.testing.assert_array_equal(result["weighted"],f["base_boundary"][300:])
        else:
            baseline,old = control.saved(out,day+"-original")
            assert baseline["unchanged"]==trace["unchanged"]
            changes = np.flatnonzero(old["requested"]!=result["requested"])
            same = int(changes[0]-1) if len(changes) else len(result["weighted"])
            assert same>=0
            for k in (*LOCATIONS,"calibration"):
                np.testing.assert_array_equal(result[k][:same//3],old[k][:same//3])
            trace["same_steps"] = same
        with target.open("xb") as handle:
            np.savez_compressed(handle,**result)
        trace["prediction"] = digest(target)
    with card.open("x") as handle:
        json.dump(trace,handle,indent=2,allow_nan=False)
        handle.write("\n")
    print(name,trace["completed"],trace["valid"],flush=True)


if __name__=="__main__":
    synthetic()
    for spec in sys.argv[5:]:
        run(*(Path(v) for v in sys.argv[1:5]),spec)
