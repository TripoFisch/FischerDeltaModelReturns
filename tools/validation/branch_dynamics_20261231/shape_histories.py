"""No-change controls and bounded geometry interventions on six locked replays."""
from functools import partial
from pathlib import Path
from unittest.mock import patch
from io import BytesIO
import hashlib
import json
import sys

import h5py
import numpy as np

from branch_projection import (CHANNELS,LOCATIONS,NAMES,PRIOR,read,weights)
from clock_compare import identify,residual
from common_water import STATIONS,FT,CFS
from control import ARCHIVE,CASES,DAYS,digest,opened,origin,project
import fourpt
from island_control import readings
from island_run import budget,projected
from mesh_geometry import CLOCK,cuts,surveys,topology
from section_run import modified
import island_mesh

HERE = Path(__file__).resolve().parent
CONTROL = HERE.parent/"steamboat_projection_20261231"
SHAPES = ("grid","distributed","equivalent")
MODELS = (*NAMES,*SHAPES)
AXES = ("chord","local","instant")
COORDS = weights()


def install(net,run,op,specs,method,details):
    mode = "paired" if method=="paired" else "coupled"
    island_mesh.connect(net,run,op,specs,mode=mode)
    if method not in SHAPES:
        return
    # Hydraulic lengths, network ordering and device sections must remain
    # in the same orientation. Only the virtual profiles in two reaches move.
    receipt = read(fourpt.HERE/"receipt.json")
    assert receipt["eligibility"]["continuous"] and receipt["weight"]==[.25,.5,.25]
    starts = {(r["day"],r["site"],r["variant"]):r for r in fourpt.mesh.table(fourpt.HERE/"starts.csv")
              if r["mode"]=="continuous"}
    for code,ch in CHANNELS.items():
        meta = topology(net,code)
        j = net.channel_ids.index(ch)
        assert op.chan_index[ch]==j
        u,v,length,n,profiles = net.channels[j]
        data,stamp = fourpt.mapping(net,code,cuts(surveys(code)),"continuous")
        assert stamp==receipt["transfers"]["continuous"][code]["main"]
        slope,frames = data[method]
        if method!="equivalent":
            assert slope==n
        initial,record = fourpt.transfer(length,data["original"],data[method],run.initial[1][j])
        expected = starts[details["day"],code,method]
        for k,x in record.items():
            np.testing.assert_allclose(x,float(expected[k]),rtol=1.e-12,atol=1.e-13)
        for before,after in ((profiles[0],frames[0]),(profiles[-1],frames[-1])):
            np.testing.assert_array_equal(before,after)
        sections = frames[::2]
        net.channels[j] = (u,v,length,float(slope),sections)
        net.midpoints[j] = frames[1::2]
        run.initial[1][j] = initial
        assert net.node_ids[u]==meta["up"] and net.node_ids[v]==meta["down"]
        assert meta["length"]==length
        details["transfer"][code] = dict(**record,length=length,coefficient=float(slope),
                                         points=len(sections),old=len(profiles),up=meta["up"],down=meta["down"])
    op.sections = net.channels


def interpolate(y,fraction):
    n = y.shape[1]-1
    assert n>=1 and 0.<=fraction<=1.
    k = min(int(fraction*n),n-1)
    a = fraction*n-k
    return y[:,k]*(1.-a)+y[:,k+1]*a


def align(points,ends):
    """Preserve exact step ends and interpolate the interior departure from their chord."""
    w = np.linspace(0.,1.,points.shape[1])
    delta = ends-points[:,[0,-1]]
    adjusted = points+delta[:,0,None]*(1.-w)+delta[:,1,None]*w
    adjusted[:,0],adjusted[:,-1] = ends[:,0],ends[:,1]
    np.testing.assert_array_equal(adjusted[:,[0,-1]],ends)
    return adjusted,float(abs(delta).max())


def project_stations(t,fixed,profiles,record,division):
    assert t.shape==division.shape
    fields = dict(t=t,subdivided=division)
    for pos in LOCATIONS:
        result = np.repeat(fixed[None],len(AXES),axis=0)
        for code in CHANNELS:
            j = list(STATIONS).index(code)
            q,z,inst = profiles[code]
            assert q.shape==z.shape==inst.shape
            x = COORDS[pos][code]
            result[0,:,j] = readings(q,z,x)
            result[1,:,j,0] = interpolate(q,x)
            result[1,:,j,1] = interpolate(z,x)
            result[2,:,j,0] = interpolate(inst,x)
            result[2,:,j,1] = result[1,:,j,1]
            if q.shape[1]==2:
                np.testing.assert_array_equal(result[1,:,j],result[0,:,j])
            for f in (0.,1.):
                np.testing.assert_array_equal(interpolate(q,f),q[:,int(f)*(q.shape[1]-1)])
        assert np.isfinite(result).all()
        fields[pos] = result
    record.update(rows=len(t),sampled_divisions=int(division.sum()))
    return fields


def reference(base,control,record):
    # The stored channel flow is already 60/40. Interpolate the internal
    # point departure from the chord, allowing only stored precision.
    tf = base/ARCHIVE
    t = control["t"]
    first = origin(tf,t[:1])
    last = origin(tf,t[-1:])
    selected = slice(first,last+1,3)
    prev = slice(first-1,last,3)
    series = {}
    with h5py.File(tf,"r") as h:
        stamps,layout = identify(h)
        earlier = read(CLOCK/"receipt.json")
        assert layout==earlier["layout"] and stamps==earlier["attributes"]
        data = h["hydro/data"]
        for s in CHANNELS:
            col = layout[s]
            j = col["index"]
            points = col["columns"]
            np.testing.assert_array_equal(col["fraction"],np.linspace(0.,1.,len(points)))
            rate = data["channel flow"][selected,j,:].astype(float)
            now = data["inst flow"][selected,points].astype(float)
            old = data["inst flow"][prev,points].astype(float)
            assert residual(rate,now[:,[0,-1]],old[:,[0,-1]],.6)["unexplained"]==0
            level = data["channel stage"][selected,j,:].astype(float)*FT
            level += h["hydro/geometry/channel_bottom"][:,j][None]*FT
            instantaneous = data["inst water surface"][selected,points].astype(float)*FT
            value,dq = align((.6*now+.4*old)*CFS,rate*CFS)
            z,dz = align(instantaneous,level)
            assert dz<2.e-6
            record["ends"][s] = dict(points=len(points),rate_correction=dq,stage_correction=dz)
            series[s] = value,z,now*CFS
    return project_stations(t,control["midpoint"],series,record,np.zeros(len(t),dtype=bool))

def signed(net,w,p,record):
    for code,ch in CHANNELS.items():
        j = net.channel_ids.index(ch)
        a = w.volume[:,j].astype(float)
        q = w.flow[1:,j].astype(float)
        net_change = (q[:,0]-q[:,1])*300.
        error = np.diff(a)-net_change
        total = np.sum(abs(q))*150.
        ratio = float(abs(error).sum()/total)
        branch = record["transfer"].get(code)
        if branch is not None:
            assert float(np.float32(branch["stored_m3"]))==a[0]
        record["arms"][code] = dict(initial_m3=float(a[0]),final_m3=float(a[-1]),
                                   minimum_m3=float(a.min()),net_in_m3=float(net_change.sum()),
                                   max_error_m3=float(abs(error).max()),total_error_m3=float(error.sum()),
                                   error_fraction=ratio,through_m3=float(total),
                                   minimum_level_m=float(p.z[j].min()),maximum_level_m=float(p.z[j].max()))
        valid = a.min()>0. and ratio<.001
        record["balances"] = bool(record["balances"] and valid)


def simulated(base,control,record):
    day,method = record["day"],record["method"]
    t = control["t"]
    ticks,grid,old,levels = opened(day)
    ix = np.searchsorted(ticks,t)
    np.testing.assert_array_equal(ticks[ix],t)
    restore = method=="base"
    if not restore:
        del old,levels
    intervention = None if restore else partial(install,method=method,details=record)
    with patch.object(island_mesh,"across",partial(modified,variant="distributed")):
        net,run,w,p,e,z,sizes = project(base,ticks,grid,intervention)
    record["divisions"] = len(p.flow_parts)
    record["balances"] = True
    if restore:
        for attr in ("flow","volume","opening_flow"):
            np.testing.assert_array_equal(getattr(w,attr),getattr(old,attr))
        for x,y in zip(p.z,levels,strict=True):
            np.testing.assert_array_equal(x,y)
        fixed = control["midpoint"]
    else:
        mode = method if method in NAMES else "coupled"
        proof = budget(net,run,w,p,e,z,sizes,mode)
        record["budgets"] = proof
        record["balances"] = proof["balances"]
        projection = projected(net,w,p,ticks,day,mode)
        np.testing.assert_array_equal(projection["t"],t)
        fixed = projection["values"]
        if method in NAMES:
            current = read(PRIOR/"receipt.json")["details"][day][method]
            assert all(current[k]==v for k,v in proof.items())
            buf = BytesIO()
            np.savez(buf,**projection)
            assert hashlib.sha256(buf.getbuffer()).hexdigest()==current["projection"]
            assert record["divisions"]==current["divided_steps"]
    signed(net,w,p,record)
    series = {}
    divided = np.isin(ix,list(p.flow_parts))
    for code,ch in CHANNELS.items():
        j = net.channel_ids.index(ch)
        q = p.q[j][ix].astype(float)
        before = p.q[j][ix-1].astype(float)
        mean = .6*q+.4*before
        steps = w.flow[ix,j].astype(float)
        np.testing.assert_allclose(mean[~divided][:,[0,-1]],steps[~divided],atol=1.e-4,rtol=1.e-6)
        value,dq = align(mean,steps)
        levels_now = p.z[j][ix].astype(float)
        series[code] = value,levels_now,q
        record["ends"][code] = dict(points=q.shape[1],rate_correction=dq,stage_correction=0.)
    return project_stations(t,fixed,series,record,divided)


def run(base,history,out,day,method):
    assert day in DAYS and method in MODELS
    assert read(fourpt.HERE/"receipt.json")["eligibility"]["continuous"]
    original = method if method in NAMES else "coupled"
    template = history/(day+"-"+original+".npz")
    receipt = read(CONTROL/"receipt.json")
    assert receipt["points"]==COORDS
    lock = receipt["locks"][day]["records"][original]
    assert digest(template)==lock["projection"] and lock["water"]==CASES[day]["water_sha256"]
    with np.load(template,allow_pickle=False) as f:
        inputs = {k:f[k] for k in f.files}
    assert inputs["t"][0]>CASES[day]["issue"] and inputs["t"][-1]==CASES[day]["last"]
    out.mkdir(mode=0o700,exist_ok=True)
    card = out/(day+"-"+method+".json")
    data = card.with_suffix(".npz")
    assert not card.exists() and not data.exists()
    meta = dict(day=day,method=method,control=lock["projection"],water=lock["water"],arms={},
                geometry=digest(fourpt.HERE/"receipt.json"),transfer={},ends={},divisions=0,
                solver=True,balances=True)
    try:
        fields = reference(base,inputs,meta) if method=="dsm" else simulated(base,inputs,meta)
    except (RuntimeError,ValueError) as exc:
        if not any(k in str(exc).lower() for k in ("step","converg","dry","singular")):
            raise
        meta.update(solver=False,balances=False,failure=str(exc))
    else:
        if method in NAMES:
            for key in LOCATIONS:
                np.testing.assert_array_equal(fields[key][0],inputs[key])
            meta["exact"] = True
        with data.open("xb") as f:
            np.savez_compressed(f,**fields)
        meta["prediction"] = digest(data)
    with card.open("x") as f:
        json.dump(meta,f,allow_nan=False,indent=2)
        f.write("\n")
    print(day,method,meta["solver"],meta["balances"],meta.get("sampled_divisions"),flush=True)


if __name__=="__main__":
    for pair in sys.argv[4:]:
        run(*(Path(x) for x in sys.argv[1:4]),*pair.split(":"))
