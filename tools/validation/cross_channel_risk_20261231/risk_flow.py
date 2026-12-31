"""Predeclared conditional DCC apertures with one issue state and a hydraulic receipt."""
from functools import partial
from pathlib import Path
from unittest.mock import patch
from itertools import combinations
import hashlib
import json
import sys

import numpy as np

import audit_river as budget
from audit_river import (ARCHIVE,CASES,DAYS,GATE,LOCATIONS,PATHS,STATIONS,CONTROL,read,digest,
                         opened,origin,project,network,places)
from branch_projection import CHANNELS,snapshots,weights
from cross_flow import extract
from fdmr_plugins.dsm2 import operate
from island_control import readings
from island_run import budget as linked,projected
from section_run import modified
import island_mesh

HERE = Path(__file__).resolve().parent
BRIDGE = HERE.parent/"cross_channel_log_20261231"
BALANCE = HERE.parent/"fork_balance_20261231"
KINDS = ("base","coupled")
DELAYS = {"hold":None,"early":48,"later":168}
RUNS = ("original",*DELAYS)
POINTS = weights()


def scenario(known,future_steps,case):
    """Only the last known setting, the fixed horizon and a scenario label enter here."""
    assert 0.<=known<=2. and future_steps>0
    steps = np.arange(1,future_steps+1)
    h = DELAYS[case]
    if h is None:
        return np.full(len(steps),float(known))
    return known*np.clip((12*(h+1)-steps)/12.,0.,1.)


def apply(initial,end,case,series):
    assert 0<initial<end and end==len(series)-1
    return np.r_[series[:initial+1],scenario(float(series[initial]),end-initial,case)]


def synthetic():
    for q in (0.,1.,2.,.7):
        values = np.r_[.8,1.,q,np.full(4032,1.)]
        for name,h in DELAYS.items():
            y = apply(2,len(values)-1,name,values)
            np.testing.assert_array_equal(y[:3],values[:3])
            blank = values.copy()
            blank[3:] = np.nan
            np.testing.assert_array_equal(y,apply(2,len(values)-1,name,blank))
            assert np.all(np.diff(y[2:])<=0.) and np.all(y[2:]>=0.)
            if h is not None:
                ix = 2+12*h
                assert y[ix]==q and y[ix+6]==q/2. and y[ix+12]==y[-1]==0.
            else:
                assert y[-1]==q


def step_hash(state):
    digest = hashlib.sha256()
    for item in state:
        data = np.ascontiguousarray(item)
        digest.update(str((data.shape,data.dtype)).encode())
        digest.update(data.tobytes())
    return digest.hexdigest()


def before(w,p,clock,cut):
    # Prefix comparison includes every hydraulic endpoint, all applied external
    # flows, pool exchanges, basin water and all internal water levels through launch.
    attrs = (w.flow,w.volume,w.qext,w.pool_volume,w.opening_flow,*p.z,*p.q)
    if hasattr(w,"basin_volume"):
        attrs += (*w.basin_volume,*w.basin_flow)
    return step_hash([clock[:cut+1],*[v[:cut+1] for v in attrs]])


def configure(net,run,op,specs,*,which,member,trace,tf,issue,clock,static):
    if which=="coupled":
        island_mesh.connect(net,run,op,specs,mode=which)
    assert budget.graph(net,tf,specs)==static
    now = int((issue-op.t0)//op.dt)
    series = op.ts["dcc_op"]
    assert op.dt==300 and op.t0+now*300==issue
    assert op.t0+300*(len(series)-1)==clock[-1]
    trace["initial"] = float(series[now])
    trace["past_gate"] = step_hash([series[:now+1]])
    trace["other_series"] = step_hash([op.ts[k] for k in sorted(op.ts) if k!="dcc_op"])
    if member!="original":
        updated = apply(now,len(series)-1,member,series)
        poison = np.full(len(series),np.nan)
        poison[:now+1] = series[:now+1]
        np.testing.assert_array_equal(updated,apply(now,len(series)-1,member,poison))
        op.ts["dcc_op"] = updated
    trace["ordered"] = op.ts["dcc_op"][now+1:].copy()


def capture(f,observed):
    def wrapped(op,name):
        answer = f(op,name)
        if name.lower()==GATE:
            observed.append(answer)
        return answer
    return wrapped


def solve(base,day,which,member,trace):
    tf = base/ARCHIVE
    clock,grid,old,z = opened(day)
    issue = CASES[day]["issue"]
    cut = int(np.searchsorted(clock,issue))
    assert clock[cut]==issue
    net0,_ = network.read(tf,origin(tf,clock),2)
    static = budget.graph(net0,tf)
    gate = []
    if which!="base" or member!="original":
        del old,z
    intervention = partial(configure,which=which,member=member,tf=tf,trace=trace,
                           issue=issue,clock=clock,static=static)
    with patch.object(island_mesh,"across",partial(modified,variant="distributed")), \
         patch.object(operate.Operated,"gate_settings",capture(operate.Operated.gate_settings,gate)):
        net,run,w,p,e,heads,sizes = project(base,clock,grid,intervention)
    if which=="base" and member=="original":
        for name in ("flow","volume","opening_flow"):
            np.testing.assert_array_equal(getattr(w,name),getattr(old,name))
        for a,b in zip(p.z,z,strict=True):
            np.testing.assert_array_equal(a,b)
        del old,z
    assert len(gate)==len(clock)-1
    params = np.asarray(gate)
    assert np.all(params[:,0]==1.) and np.all(params[:,4]==2.)
    assert np.all(params[:,:7]==params[0,:7]) and np.all(params[:,7]==params[:,8])
    active = params[cut:,7]*2.
    np.testing.assert_array_equal(active,trace.pop("ordered"))
    assert params[cut-1,7]*2.==trace["initial"]
    trace["preissue"] = before(w,p,clock,cut)
    trace["preissue_gate"] = step_hash([params[:cut]])
    trace["controls"] = params[0,:7].tolist()
    trace["subdivisions"] = len(p.flow_parts)
    trace["valid"] = bool(w.volume.min()>0.)
    if which=="coupled":
        proof = linked(net,run,w,p,e,heads,sizes,which)
        trace["linked"] = proof
        trace["valid"] &= proof["balances"]
        midpoint = projected(net,w,p,clock,day,which)["values"]
    else:
        times = slice(cut+3,None,3)
        midpoint = np.stack([readings(w.flow[times,net.channel_ids.index(ch)].astype(float),
                                       p.z[net.channel_ids.index(ch)][times].astype(float),f)
                             for ch,f in zip(STATIONS.values(),places(),strict=True)],axis=1)
    history = {}
    for s,ch in CHANNELS.items():
        j = net.channel_ids.index(ch)
        history[s] = (w.flow[cut+3::3,j].astype(float),p.z[j][cut+3::3].astype(float))
    views = snapshots(POINTS,midpoint,history,midpoint)
    t = clock[cut:]
    assert len(t)==len(active)+1 and len(midpoint)==len(active)//3
    ext = w.qext[cut:].astype(float)
    ix = [net.channel_ids.index(ch) for ch in budget.CHANNELS]
    ends = w.flow[cut:,ix].astype(float)
    volumes = w.volume[cut:,ix].astype(float)
    levels = {ch:p.z[j][cut:].astype(float) for ch,j in zip(budget.CHANNELS,ix,strict=True)}
    water,checks = budget.chain(static,net,ends,volumes,ext,levels)
    trace["checks"] = checks
    trace["budgets"] = {}
    for path in PATHS:
        _,ok = budget.account(path,"USBR",water,checks)
        trace["budgets"][path] = bool(ok)
        trace["valid"] &= bool(ok)
    faces = []
    for basin,block in zip(grid.net.basins,w.basin_flow,strict=True):
        selected = np.array([grid.node_ids[i] in budget.NODES for i in basin.bank_node])
        if selected.any():
            faces.append(block[cut+1:,len(basin.face_a):][:,selected])
    assert len(faces)==1
    trace["bank_flux"] = float(np.max(abs(faces[0])))
    trace["valid"] &= trace["bank_flux"]==0.
    result = dict(t=t[3::3],gate=active,q=ends[1:,budget.CHANNELS.index(365)],**views)
    return result

def common_steps(a,b):
    changed = np.flatnonzero(a["gate"]!=b["gate"])
    n = int(changed[0]) if len(changed) else len(a["gate"])
    np.testing.assert_array_equal(a["t"],b["t"])
    np.testing.assert_array_equal(a["q"][:n],b["q"][:n])
    for position in LOCATIONS:
        np.testing.assert_array_equal(a[position][:n//3],b[position][:n//3])
    return n


def key(day,which,kind):
    assert day in DAYS and which in KINDS and kind in RUNS
    return "-".join([day,which,kind])


def saved(root,k):
    record = read(root/(k+".json"))
    path = root/(k+".npz")
    assert record["prediction"]==digest(path)
    with np.load(path,allow_pickle=False) as f:
        return record,{field:f[field] for field in f.files}


def prior(history,cross,day,which,result,trace):
    archived = day+"-"+which+".npz"
    frozen = read(CONTROL/"receipt.json")["locks"][day]["records"][which]
    proof = read(BALANCE/"receipt.json")["records"][day][which]
    bridge = read(BRIDGE/"receipt.json")["records"][day][which]
    assert frozen["projection"]==digest(history/archived)==proof["control"]
    assert bridge["archive"]==proof["digest"] and bridge["digest"]==digest(cross/archived)
    assert trace["checks"]=={k:{int(i):r for i,r in v.items()} for k,v in proof["checks"].items()}
    assert trace["budgets"]==proof["passes"] and all(proof["passes"].values())
    assert trace["valid"] and trace["controls"]==bridge["device"]
    with np.load(history/archived,allow_pickle=False) as previous:
        for k in ("t",*LOCATIONS):
            np.testing.assert_array_equal(previous[k],result[k])
    with np.load(cross/archived,allow_pickle=False) as previous:
        np.testing.assert_array_equal(previous["request"],result["gate"])
        np.testing.assert_array_equal(previous["gate"],result["gate"])
        np.testing.assert_array_equal(previous["flow"],result["q"])
    trace["projection"] = frozen["projection"]
    trace["historical"] = bridge["digest"]


def verify_members(root,day,which):
    batch = {}
    proof = {}
    for member in RUNS:
        r,case = saved(root,key(day,which,member))
        assert r["valid"] and r["completed"]
        proof[member] = r
        batch[member] = case
        if member!="original":
            initial = proof["original"]["initial"]
            np.testing.assert_array_equal(case["gate"],scenario(initial,len(case["gate"]),member))
    pairs = {}
    for a,b in combinations(RUNS,2):
        for k in ("initial","past_gate","other_series","preissue","preissue_gate","controls"):
            assert proof[a][k]==proof[b][k]
        n = common_steps(batch[a],batch[b])
        if proof[a]["initial"]==0. and "original" not in (a,b):
            assert n==len(batch[a]["gate"])
        pairs[a+"_"+b] = n
    return pairs


def run(base,history,cross,out,day,which,member):
    title = key(day,which,member)
    out.mkdir(mode=0o700,exist_ok=True)
    path = out/(title+".npz")
    card = path.with_suffix(".json")
    assert not path.exists() and not card.exists()
    if member!="original":
        for d in DAYS:
            for k in KINDS:
                pending = read(out/(key(d,k,"original")+".json"))
                assert pending["completed"] and pending["valid"] and pending["projection"]
    trace = dict(day=day,kind=which,member=member,water=CASES[day]["water_sha256"],
                 completed=False,valid=False)
    try:
        result = solve(base,day,which,member,trace)
    except (RuntimeError,ValueError) as exc:
        if not any(key in str(exc).lower() for key in ("converg","singular","step","dry")):
            raise
        trace.pop("ordered",None)
        trace["failure"] = str(exc)
    else:
        trace["completed"] = True
        trace["valid"] = bool(trace["valid"])
        if member=="original":
            requested,rule = extract(base,np.arange(CASES[day]["issue"],CASES[day]["last"]+1,300))
            assert rule==read(BRIDGE/"receipt.json")["records"][day][which]["rule"]
            assert requested[0]==trace["initial"]
            np.testing.assert_array_equal(requested[1:],result["gate"])
            prior(history,cross,day,which,result,trace)
        else:
            proof,old = saved(out,key(day,which,"original"))
            for k in ("initial","past_gate","other_series","preissue","preissue_gate","controls"):
                assert proof[k]==trace[k]
            trace["same_steps"] = common_steps(old,result)
        with path.open("xb") as stream:
            np.savez_compressed(stream,**result)
        trace["prediction"] = digest(path)
    with card.open("x") as f:
        json.dump(trace,f,indent=2,allow_nan=False)
        f.write("\n")
    print(title,trace["completed"],trace["valid"],flush=True)


if __name__=="__main__":
    synthetic()
    for case in sys.argv[5:]:
        run(*(Path(x) for x in sys.argv[1:5]),*case.split(":"))
