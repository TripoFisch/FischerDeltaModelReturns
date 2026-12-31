"""Separate the storage assignment, northern route, southern route and two-way exchanges."""
from functools import partial
from pathlib import Path
from unittest.mock import patch
from zipfile import ZipFile
import csv
import json
import math
import sys

import numpy as np

from connections import TIDE
from control import DAYS,digest
from island_mesh import append,opening,resistance,MTL,G
from locations import ARCHIVE,utm
from mapped_banks import LHT_N,LHT_S
from marsh_flow import OLD,VARIANTS,SURFACE,SOURCE,POOLS,read,flux
from native_replay import volume
from overflow import integrate
from section_run import modified
import island_mesh
import island_run

HERE = Path(__file__).resolve().parent
FOOTPRINT = HERE.parent/"little_holland_20261231"
LIBERTY = HERE.parent/"liberty_network_20261231"
CASES = ("aggregate","north","south","through")
METHODS = ("combined","coupled")
MAPPED = "9977f58a24577befded88b81b73412d3e1c8133adedce04f1be3ceb4bdd049fd"
CUTS = "78dee6d15758e17c57dc0f9cbb8314554ea18404936a89ce1440ecbe34e62d6d"
BASIN = "little_holland"


def rows(name,pin):
    path = FOOTPRINT/name
    assert digest(path)==pin
    with path.open() as f:
        return list(csv.DictReader(f))


def partition():
    assert digest(SURFACE)==SOURCE
    config = read(SURFACE)
    table = config["native_table"]
    prior = config["curves"]["depth"]
    assert config["adequate"] and prior["accepted"]
    z,northern = map(np.asarray,prior["north"])
    a = np.interp(z,*table)
    observed = [r for r in rows("connected.csv",MAPPED) if r["case"]=="central" and r["neighbors"]=="4"]
    assert np.array_equal(TIDE,[float(r["tide_m"]) for r in observed])
    connected = np.array([float(r["clean_m2"]) for r in observed])
    shares = np.diff(np.r_[0.,connected])/np.diff(np.r_[0.,np.interp(TIDE,z,a)])
    assert np.all((shares>0.)&(shares<1.))
    take = shares[np.clip(np.searchsorted(TIDE,z),0,len(TIDE)-1)]
    island = np.cumsum(np.diff(np.r_[0.,a])*take)
    north = np.cumsum(np.diff(np.r_[0.,northern])*(1.-take))
    south = a-island-north
    for piece in (island,south,north):
        assert min(piece)>0. and np.all(np.diff(piece)>=0.)
    np.testing.assert_allclose(np.interp(TIDE,z,island),connected,rtol=1.e-12)
    return {k:(z.tolist(),w.tolist()) for k,w in
            (("liberty",south),("liberty_north",north),(BASIN,island),("merged",north+island))}


def apertures(layout):
    assert digest(layout)==ARCHIVE
    with ZipFile(layout) as f:
        geo = json.loads(f.read("geometry.json"))
    coord = {r["id"]:utm(r["lon"],r["lat"]) for r in geo["nodes"] if r["id"] in (317,318)}
    lookup = {r["id"]:r for r in geo["elements"] if r["id"] in (399,714)}
    stat = {r["opening"]:r for r in rows("openings.csv",CUTS) if math.isclose(float(r["tide_m"]),MTL)}
    info = {}
    part = partition()
    inside = .5*math.sqrt(np.interp(MTL,*part[BASIN]))
    for key,site,reach,node in (("north",LHT_N,399,317),("south",LHT_S,714,318)):
        leg = math.dist(coord[node],site)
        route = leg+inside
        width = float(stat[key]["width_m"])
        depth = float(stat[key]["mean_depth_m"])
        area = float(stat[key]["area_m2"])
        assert stat[key]["unresolved"]=="False" and math.isclose(area,width*depth)
        perimeter = width+2.*depth
        n = lookup[reach]["manning"]
        coefficient = resistance(n,route,area,perimeter)
        info[key] = dict(node=node,channel=reach,to_mouth_m=leg,inside_m=inside,
                         length_m=route,area_m2=area,perimeter_m=perimeter,
                         roughness=n,coefficient=float(coefficient))
    return info


def install(net,run,*args,shape,ends,mode):
    slot = net.pool_names.index("liberty")
    native = net.pools[slot][0]
    h = run.initial[2][slot][0]
    assert np.array_equal(native,read(SURFACE)["native_table"])
    OLD(net,run,*args)
    for k in POOLS:
        pos = net.pool_names.index(k)
        old,terms,idx = net.pools[pos]
        assert len(terms)==2 and run.initial[2][pos][0]==h
        assigned = "merged" if k=="liberty_north" and mode=="aggregate" else k
        net.pools[pos] = shape[assigned],terms,idx
    active = [*POOLS]
    if mode!="aggregate":
        links = []
        for name,info in ends.items():
            if mode not in ("through",name):
                continue
            j = net.channel_ids.index(info["channel"])
            assert net.channels[j][3]==info["roughness"]
            links.append(opening(net.node_ids.index(info["node"]),info["coefficient"]))
        assert len(links)==(2 if mode=="through" else 1)
        append(net,run,BASIN,shape[BASIN],links,h)
        active.append(BASIN)
    tests = np.unique(np.r_[native[0],TIDE,h])
    tables = [net.pools[net.pool_names.index(k)][0] for k in active]
    np.testing.assert_allclose(sum(np.interp(tests,*p) for p in tables),
                               np.interp(tests,*native),rtol=1.e-12)
    np.testing.assert_allclose(sum(volume(p,tests) for p in tables),
                               volume(native,tests),rtol=1.e-12,atol=1.e-8)



def budgets(net,run,w,p,e,z,sizes,mode,variant,branch):
    record = flux(net,run,w,p,e,z,sizes,mode,branch,variant)
    if branch=="aggregate":
        assert BASIN not in net.pool_names
        return record
    j = net.pool_names.index(BASIN)
    table,openings,idx = net.pools[j]
    size = sizes[j]
    assert size==len(openings)+1 and idx<0
    offset = sum(a+1 for a in sizes[:j])
    history = np.vstack([run.initial[2][j],e[:,offset:offset+size]])
    levels = history[:,0]
    wet = volume(table,levels)
    np.testing.assert_allclose(wet[1:],e[:,offset+size],rtol=1.e-10,atol=1.e-7)
    assert wet.min()>0.
    flow = integrate(history[:,1:],run,p.flow_parts,offset)
    exchange = {}
    peak = opposite = 0.
    for i,(node,a,b,_,_) in enumerate(openings):
        assert a==b and a>0.
        side = {317:"north",318:"south"}[net.node_ids[node]]
        assert branch in ("through",side)
        dz = z[:,node]-levels[1:]
        q = history[1:,i+1]
        residual = dz-q*abs(q)/(2.*G*a*a)
        peak = max(peak,float(abs(residual).max()))
        opposite = max(opposite,float(np.where(dz*q<0.,abs(dz),0.).max()))
        dv = run.dt*flow[:,i]
        exchange[side] = dict(node=net.node_ids[node],coefficient=a,
                              inward_m3=float(np.maximum(dv,0.).sum()),
                              outward_m3=float(np.maximum(-dv,0.).sum()),
                              peak_in_m3s=float(flow[:,i].max()),peak_out_m3s=float(-flow[:,i].min()))
    residual = np.diff(wet)-run.dt*flow.sum(axis=1)
    total = run.dt*abs(flow).sum()
    rate = float(abs(residual).sum()/total)
    valid = rate<.001 and peak<=.0002 and opposite<=.0002
    record["balances"] = bool(record["balances"] and valid)
    record["surfaces"][BASIN] = dict(minimum_m3=float(wet.min()),peak_m3=float(wet.max()),
                                     head_error_m=peak,opposing_m=opposite,residual=rate)
    record["tract"] = dict(low_m=float(levels.min()),high_m=float(levels.max()),
                           initial_m=float(levels[0]),initial_m3=float(wet[0]),end_m3=float(wet[-1]),
                           gross_m3=float(total),maximum_m3=float(abs(residual).max()),
                           integrated_m3=float(residual.sum()),exchanges=exchange)
    return record


def run(base,reference,layout,out,branch,variant,tasks):
    assert branch in CASES and variant in VARIANTS
    directory = out/(branch+"-"+variant)
    directory.mkdir(mode=0o700,parents=True,exist_ok=True)
    shape,ends = partition(),apertures(layout)
    fixed = partial(install,mode=branch,shape=shape,ends=ends)
    with (patch.object(island_mesh,"across",partial(modified,variant=variant)),
          patch.object(island_mesh,"redistribute",fixed),
          patch.object(island_run,"budget",partial(budgets,branch=branch,variant=variant))):
        for task in tasks:
            day,method = task.split(":")
            assert day in DAYS and method in METHODS
            island_run.run_trial(base,reference,directory,day,method)


if __name__=="__main__":
    if sys.argv[1]=="geometry":
        summary = dict(area=partition(),links=apertures(Path(sys.argv[2])))
        with Path(sys.argv[3]).open("x") as stream:
            json.dump(summary,stream,indent=2,allow_nan=False)
            stream.write("\n")
    else:
        run(*(Path(p) for p in sys.argv[1:5]),*sys.argv[5:7],sys.argv[7:])
