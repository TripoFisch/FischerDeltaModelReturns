"""Write a blinded western EC and stage record before accessing supplemental gauges."""
from pathlib import Path
from unittest.mock import patch
import json
import shutil
import sys

import numpy as np
from fdmr_plugins.dsm2 import operate
import breach
import gate_cases
import pressure_cases
from marsh import CASES, HERE, MC, clock, package, save, sha

POSITIONS=("agency","card")
SITES=("SNC","CYG")
ARMS=("base","bend","rim")
WORK=MC/"western"
FT=.3048


def points():
    geo=json.loads((HERE/"west-gauge-map.json").read_bytes())
    assert sorted(k for k,x in geo.items() if x["eligible"])==sorted(SITES)
    result=[]
    for site in SITES:
        for variant in POSITIONS:
            x=geo[site][variant]["neighbors"][0]
            result.append((site+"-"+variant,x["channel"],x["model_m"]))
    return result


def scratch(c):
    # Only the solver's pre-transfer DSM2 input is cached. Copy and check
    # this run's same-guest cache so no new output can overwrite old trials.
    dest=WORK/c
    dest.mkdir(exist_ok=True,parents=True)
    source=MC/c/(c+"-cold.bin")
    sig=source.with_suffix(".sha256")
    assert not source.is_symlink() and sha(source)==sig.read_text()
    for item in (source,sig):
        target=dest/item.name
        if not target.exists():
            shutil.copyfile(item,target)
        assert sha(target)==sha(item) and not target.is_symlink()
    return dest


def generate(c,a):
    assert a in ARMS and c in CASES
    ref=MC/(c+"-"+a+".npz")
    assert ref.is_file()
    label=c+"-"+a
    start,end=clock(c)
    folder=package(c)/("20261119T1200Z-asof" if c=="nov19" else "run")
    tf=folder/"output/hist_fc_mss.h5"
    dest=scratch(c)
    source=MC/(c+"-path.npz")
    proof=json.loads((HERE/(c+"-path-proof.json")).read_bytes())
    assert proof["sha256"]==sha(source)
    cse=proof["positions_ft"]["CSE"]
    sample=points()
    simulator=operate.simulate
    transport=breach.qd.run
    state,history=[],[]
    measurements={}

    def observe(op,run,specs,first,watch=None,points=False):
        assert points and watch is not None and op.dt==300
        for name,ch,x in sample:
            assert 0<=x<=op.lengths[op.chan_index[ch]]*FT
        if a=="base":
            other=operate.HydroWater(op,tf,len(next(iter(op.ts.values()))))
        pos=[(ch,x/FT) for name,ch,x in sample]+[cse]
        imposed=np.array(run.stage[0][1],copy=True)
        def see(i,w):
            watch(i,w)
            if w.time<=start or (w.time-start)%900: return
            state.append([w.time,*[w.at(*s)[0] for s in pos]])
            if a=="base":
                other.s=first+1+i
                history.append([other.at(*s)[0] for s in pos])
        z,q,e,m=simulator(op,run,specs,first,watch=see,points=points)
        np.testing.assert_array_equal(z[:,run.stage[0][0]],imposed)
        return z,q,e,m

    def track(*args,**kw):
        if len(args)<6 or isinstance(args[0],(str,Path)) or not args[5]:
            return transport(*args,**kw)
        g=args[2]
        added=[(key,g.channel_ids.index(ch),pos) for key,ch,pos in sample]
        n=len(added)
        ix,y,tr,b=transport(*args[:5],[*args[5],*added],*args[6:],**kw)
        measurements["ec"]=y[:,-n:].copy()
        return ix,y[:,:-n],tr,b

    module,run=(gate_cases,gate_cases.run) if a=="base" else (pressure_cases,pressure_cases.trial)
    def private(path,record):
        (WORK/path).write_text(json.dumps(record,allow_nan=False,default=lambda v:v.item()))
    with (patch.object(module,"MC",WORK),patch.object(module,"save",private),
          patch.object(operate,"simulate",observe),patch.object(breach.qd,"run",track)):
        run(c,a)

    # Keep original and extra predictions separate.
    result=WORK/(label+".npz")
    monitor=dest/(label+"-monitor.npz")
    control=MC/c/monitor.name
    official=json.loads((HERE/(label+"-trace.json")).read_bytes())
    assert sha(control)==official["monitor_sha256"]
    trace=json.loads((WORK/(label+"-trace.json")).read_bytes())
    assert sha(monitor)==trace["monitor_sha256"]
    receipt=json.loads((WORK/(label+".json")).read_bytes())
    assert receipt["minimum"]>=0 and receipt["residual"]<1e-6
    with np.load(ref) as old,np.load(result) as fresh,np.load(monitor) as m,np.load(control) as k,np.load(source) as h:
        t=old["t"]
        np.testing.assert_array_equal(fresh["t"],t)
        np.testing.assert_array_equal(np.arange(start+900,end+1,900),t)
        x=np.asarray(state)
        np.testing.assert_array_equal(x[:,0],t)
        np.testing.assert_array_equal(x[:,0],h["t"][2::3])
        np.testing.assert_allclose(old["y"],fresh["y"],rtol=0,atol=1e-5)
        np.testing.assert_array_equal(k["stages"],m["stages"])
        peak=float(np.max(np.abs(old["y"]-fresh["y"])))
        j=h["stations"].tolist().index("CSE")
        if a=="base":
            dsm=np.asarray(history)
            np.testing.assert_allclose(dsm[:,-1],h["hydro"][2::3,j,0],rtol=0,atol=1e-5)
            np.testing.assert_allclose(x[:,-1],h["own"][2::3,j,0],rtol=0,atol=1e-5)
            measurements["dsm2"]=dsm
        else:
            np.testing.assert_allclose(x[:,-1],m["stages"][2::3,9],rtol=0,atol=1e-5)
        measurements.update(t=t,own=x[:,1:])
    assert all(np.isfinite(x).all() for x in measurements.values())
    assert measurements["ec"].min()>=0
    assert measurements["ec"].shape==(len(t),len(sample))
    record=WORK/(label+"-frozen.npz")
    np.savez_compressed(record,**measurements)
    log=dict(case=c,option=a,points=sample,own_and_hydro_last_stage="CSE",n=len(t),sha256=sha(record),
             original=sha(ref),control=sha(control),peak_ec_change=peak,
             schedule_verified=True,source_hydro=proof["sha256"],tidefile=sha(tf) if a=="base" else None,
             salt_residual=receipt["residual"],water_continuity=receipt["water_continuity"],
             island=trace.get("island"))
    private(label+"-frozen.json",log)
    print(label,log["sha256"],peak,flush=True)


def freeze():
    summary={}
    for c in CASES:
        for a in ARMS:
            label=c+"-"+a+"-frozen"
            r=json.loads((WORK/(label+".json")).read_bytes())
            assert r["sha256"]==sha(WORK/(label+".npz")) and r["peak_ec_change"]<=1e-5
            summary[label]=r
    save("western-frozen.json",summary)
    print("Predictions frozen",len(summary),sha(HERE/"western-frozen.json"))


if __name__=="__main__":
    if sys.argv[1]=="freeze":
        freeze()
    else:
        for option in sys.argv[2:]:
            generate(sys.argv[1],option)
