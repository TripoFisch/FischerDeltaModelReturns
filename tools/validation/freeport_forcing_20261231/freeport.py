"""Analyze the six historical inflow schedules without altering any archived files."""
from pathlib import Path
import json
import sys
import tomllib

import h5py
import numpy as np

from audit_river import (CASES,DAYS,CONTROL,LOCATIONS,read,digest,opened,network,ARCHIVE,
                         origin,CFS,FT,residual,storage)
from fdmr_plugins.dsm2.dss import Dss
from schedule_origin import MANIFEST

HERE = Path(__file__).resolve().parent
BUDGET = HERE.parent/"fork_balance_20261231"
PATH = "/FILL+CHAN/RSAC155/FLOW//15MIN/FDMR-LIVE/"
FILE = "dss/fa0a919ac22dafb4-bndryinput.dss"
REACHES = (703,702,701,700,410,411,412,413,414)
NODES = (703,702,701,700,330,331,332,333,334)
METER = 11615./24178.
MODELS = ("base","dsm","paired","coupled")
GROUPS = ("hold","average","repeat")
MINIMUM = 1008


def package_inputs(base,package):
    assert digest(package/"manifest.json")==MANIFEST
    m = read(package/"manifest.json")
    material = read(base/"materialization.json")
    token = digest(base/FILE)
    assert token==digest(package/FILE)==m["files"][FILE]["sha256"]==material["files"][FILE]["sha256"]
    assert token.startswith("fa0a919ac22dafb4")
    history = package/"original_inputs"
    names = ("000-boundary_flow_delta_historical.inp","003-channel_std_delta_grid.inp",
             "016-output_flow_calib.inp","033-config.inp")
    source = {}
    for name in names:
        source[name] = digest(history/name)
        assert source[name]==m["files"]["original_inputs/"+name]["sha256"]
    contents = [(history/name).read_text().splitlines() for name in names]
    source_row = next(line.split() for line in contents[0] if line.split()[:1]==["sac"])
    assert source_row[:4]==["sac","330","1","last"]
    version = next(line.split()[1] for line in contents[3] if line.split()[:1]==["HISTFLOWVERSION"])
    assert source_row[5].replace("${HISTFLOWVERSION}",version)==PATH
    field = next(line.split() for line in contents[2] if line.split()[:1]==["FPT"])
    assert field[:4]==["FPT","414","11615","flow"] and field[5]=="inst"
    cfg = base/"region/dsm2.toml"
    rows = tomllib.loads(cfg.read_text())["live"]
    live = next(x for x in rows if x["path"]=="/FILL+CHAN/RSAC155/FLOW//15MIN/")
    assert live["source"]=="usgs" and live["site"]=="11447650" and live["units"]=="CFS"
    assert live["average_h"]==25 and live["forecast"]["point"]=="FPOC1"
    return dict(manifest=MANIFEST,source=token,config=digest(cfg),files=source,version=version,
                live=live,projection=METER,original_position=.5,as_issued=False)


def window(day):
    start = CASES[day]["issue"]
    stop = CASES[day]["last"]
    return np.arange(start-25*3600,stop+1,300)


def source_series(base,t):
    reader = Dss(str(base/"runtime/dsstool"))
    desired = t[::3]
    points,unit,kind = reader.read(str(base/FILE),PATH,int(t[0]),len(desired))
    assert unit.upper()=="CFS" and len(points)==len(desired)
    report = dict(unit=unit,kind=kind,missing=sum(q is None for q in points),n=len(desired))
    stored = np.array(points,dtype=float)*CFS
    assert np.isfinite(stored).all()
    # Limits of hold and interpolation conventions are kept separately.
    prior = stored[np.arange(len(t))//3]
    next_value = stored[(np.arange(len(t))+2)//3]
    linear = np.interp(t,desired,stored)
    return report,dict(previous=prior,following=next_value,linear=linear)


def graph(net,h):
    chain = (*NODES,335)
    included = {n:[] for n in NODES}
    layout = {}
    for ch,(a,b,length,_,_) in zip(net.channel_ids,net.channels,strict=True):
        ends = [net.node_ids[i] for i in (a,b)]
        if any(p in NODES for p in ends):
            assert ch in REACHES
            k = REACHES.index(ch)
            assert ends==[chain[k],chain[k+1]]
            layout[ch] = dict(start=ends[0],end=ends[1],length=float(length))
    assert set(layout)==set(REACHES)
    assert all(net.node_ids[i] not in NODES for p in net.pools for i,*_ in p[1])
    assert all(net.node_ids[i] not in NODES for p in net.links for i in p[:2])
    geo = h["hydro/geometry"]
    for row in geo["node_flow_connections"]:
        n = int(row["ext_node_no"])
        if n not in NODES:
            continue
        assert row["flow_type"].decode().lower().strip()=="qext"
        col = int(row["flow_index"])-1
        code = row["flow_name"].decode().lower().strip()
        assert code==geo["qext"][col]["name"].decode().lower().strip()
        included[n].append((code,col))
    col = [j for name,j in included[330] if name=="sac"]
    assert len(col)==1
    assert all(not included[node] for node in (700,701,702,703))
    assert all(abs(layout[c]["length"]-FT*size)<.1 for c,size in zip((410,411,412,413,414),(14037,18880,17341,11828,24178),strict=True))
    return dict(segments=layout,external=included,column=col[0],
                distance_m=sum(layout[c]["length"] for c in (410,411,412,413))+.5*layout[414]["length"])

def channels(path,day,net,t):
    indices = [net.channel_ids.index(c) for c in REACHES]
    if path is None:
        ticks,grid,w,z = opened(day)
        ix = np.searchsorted(ticks,t)
        np.testing.assert_array_equal(ticks[ix],t)
        assert [grid.channel_ids[j] for j in indices]==list(REACHES)
        for b in grid.net.basins:
            assert all(grid.node_ids[k] not in NODES for k in b.bank_node)
        q = w.flow[ix[:,None],np.array(indices)[None,:]].astype(float)
        volumes = w.volume[ix[:,None],np.array(indices)[None,:]].astype(float)
        levels = {c:z[j][ix].astype(float) for c,j in zip(REACHES,indices,strict=True)}
        return q,volumes,w.qext[ix].astype(float),levels
    first = origin(path,t)
    take = slice(first,first+len(t))
    with h5py.File(path,"r") as f:
        data = f["hydro/data"]
        geo = f["hydro/geometry"]
        q = data["channel flow"][take][:,indices,:].astype(float)*CFS
        lengths = f["hydro/input/channel"]["length"][indices].astype(float)*FT
        volumes = data["channel avg area"][take][:,indices].astype(float)*lengths*FT**2
        source = data["qext flow"][take].astype(float)*CFS
        points = geo["hydro_comp_point"][:]
        levels = {}
        for c,j in zip(REACHES,indices,strict=True):
            group = sorted((float(r["distance"]),int(r["comp_index"])-1)
                           for r in points if int(r["channel"])==j+1)
            assert len(group)==len(net.channels[j][4])
            levels[c] = data["inst water surface"][take,[k for _,k in group]].astype(float)*FT
        return q,volumes,source,levels


def account(net,chart,clock,q,volumes,sources,levels):
    tests = {}
    estimates = np.zeros((len(clock)-1,3))
    side = np.zeros(len(estimates))
    signed = np.zeros_like(side)
    for j,c in enumerate(REACHES):
        node = NODES[j]
        incoming = q[1:,j-1,1] if j else np.zeros_like(side)
        outgoing = q[1:,j,0]
        extras = np.column_stack([sources[1:,k] for name,k in chart["external"][node]
                                  if name!="sac"]+[np.zeros_like(side)])
        primary = sources[1:,chart["column"]] if node==330 else np.zeros_like(side)
        err = incoming+extras.sum(axis=1)+primary-outgoing
        scale = .5*(abs(primary)+abs(outgoing)+abs(incoming)+abs(extras).sum(axis=1))
        tests[f"node{node}"] = residual(err,scale)
        signed += err
        side += extras.sum(axis=1)
        a = q[1:,j]
        scale = abs(a).sum(axis=1)*.5
        gross = a[:,0]-a[:,1]
        native = np.diff(volumes[:,j])/300.
        rebuilt = np.diff(storage(net,c,levels[c]))/300.
        tests[f"native{c}"] = residual(native-gross,scale)
        tests[f"table{c}"] = residual(rebuilt-gross,scale)
        weight = .5 if c==414 else 1.
        estimates += weight*np.column_stack([gross,native,rebuilt])
    predicted = q[1:,-1].mean(axis=1)
    input_flow = sources[1:,chart["column"]]
    np.testing.assert_allclose(predicted,input_flow+side-estimates[:,0]-signed,rtol=0.,atol=1.e-9)
    return tests,dict(meter=predicted,boundary=input_flow,side=side,storage=estimates[:,0],
                      numerical=signed,location=q[1:,-1,0]*(1.-METER)+q[1:,-1,1]*METER)


def frozen(history,budget,day):
    controls = read(CONTROL/"receipt.json")["locks"][day]["records"]
    proof = read(BUDGET/"receipt.json")["records"][day]
    series = {}
    times = None
    for m in MODELS:
        name = day+"-"+m+".npz"
        p = budget/name
        assert digest(p)==proof[m]["digest"] and digest(history/name)==controls[m]["projection"]
        with np.load(p,allow_pickle=False) as f:
            if times is None:
                times = f["t"]
            np.testing.assert_array_equal(times,f["t"])
            series[m] = f["midpoint"][:,0]
            for pos in LOCATIONS:
                np.testing.assert_array_equal(series[m],f[pos][:,0])
    return times,series


def capture(base,history,budget,day):
    tf = base/ARCHIVE
    t = window(day)
    first = origin(tf,t)
    net,run = network.read(tf,first,2)
    with h5py.File(tf,"r") as h:
        structure = graph(net,h)
        actual = h["hydro/data/inst qext flow"][first:first+len(t),structure["column"]].astype(float)*CFS
    assert run.qext_names[structure["column"]]=="sac"
    f,options = source_series(base,t)
    f["agreement"] = {k:float(np.max(abs(actual-v))) for k,v in options.items()}
    f["quarter_offset"] = float(np.max(abs(actual[::3]-options["previous"][::3])))
    time,old = frozen(history,budget,day)
    issue = int(np.searchsorted(t,CASES[day]["issue"]))
    assert t[issue]==CASES[day]["issue"]
    np.testing.assert_array_equal(t[issue+3::3],time)
    record = dict(day=day,water=CASES[day]["water_sha256"],graph=structure,source=f,closure={})
    data = dict(t=time,clock=t[1:],raw=actual,**old)
    for m in ("base","dsm"):
        args = channels(None if m=="base" else tf,day,net,t)
        tests,results = account(net,structure,t,*args)
        rate = results["boundary"]
        check = .6*actual[1:]+.4*actual[:-1]
        f[m+"_step"] = float(np.max(abs(rate-check)))
        np.testing.assert_array_equal(results["meter"][issue+2::3],old[m])
        data.update({m+"_"+k:v for k,v in results.items()})
        record["closure"][m] = tests
    record["checked"] = all(item["passed"] for tests in record["closure"].values() for item in tests.values())
    return record,data

def run(base,package,history,budget,out):
    origin = package_inputs(base,package)
    out.mkdir(mode=0o700)
    for day in DAYS:
        record,data = capture(base,history,budget,day)
        record["identity"] = origin
        path = out/(day+".npz")
        with path.open("xb") as f:
            np.savez_compressed(f,**data)
        record["digest"] = digest(path)
        with path.with_suffix(".json").open("x") as f:
            json.dump(record,f,allow_nan=False,indent=2)
            f.write("\n")
        print(day,record["checked"],record["source"],flush=True)


if __name__=="__main__":
    run(*(Path(x) for x in sys.argv[1:]))
