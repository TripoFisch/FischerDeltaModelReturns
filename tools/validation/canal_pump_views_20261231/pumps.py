"""Locked intake alternatives. No observations, fitted lag or fitted mixture enter these functions."""
from __future__ import annotations

import numpy as np

from fdmr_plugins import canal
from fdmr_runner import canals

from compare_pumps import distance, private_version
from measurements import check, digest
from pump_archive import SITES, BANDS, read

FIELDS = tuple(BANDS)


def choose(geometry, cells, station):
    options = sorted((distance(geometry["lines"][k],station),k) for k in cells)
    selected = [(d,k) for d,k in options if d<=500.]
    check(selected and all(abs(k-selected[0][1])<=1 for _,k in selected), "station outside route")
    return selected


def columns(reach, family, selections, through):
    """Addresses are tied to this geometry and this clock."""
    vals, times = {k:[] for k in selections},[]
    for (group,_),day in sorted(reach.days.items()):
        if group!=family:
            continue
        t = np.asarray(day.layout.times)
        keep = t<=through
        if not keep.any():
            continue
        times.append(t[keep])
        data = day.path.read_bytes()
        for name,ids in selections.items():
            col = day.layout.column(name)
            vals[name].append(col.decode(day.layout.raw(data,col)[:,0,ids][keep]).astype(float))
    return np.concatenate(times),{k:np.vstack(v) for k,v in vals.items()}


def passage(t, speed, length):
    """Travel in continuous forward-flow spells, never crossing a dry interval or reversal."""
    check(length>0 and np.all(np.diff(t)>0), "invalid channel clock or length")
    departure = np.full(len(t),np.nan)
    wet = np.isfinite(speed)&(speed>0.)
    limits = np.flatnonzero(np.diff(np.r_[False,wet,False]))
    for a,b in limits.reshape(-1,2):
        if b<=a+1:
            continue
        # Integrate distance, with linearly changing through velocity on a short step.
        path = np.r_[0.,np.cumsum(np.diff(t[a:b])*.5*(speed[a+1:b]+speed[a:b-1]))]
        upstream = path-length
        departure[a:b] = np.interp(upstream,path,t[a:b],left=np.nan)
    return departure


def sample(t, departure, values):
    """Only sample a supported input. Never bridge a missing bracket."""
    check(np.all(np.diff(t)>0) and np.shape(t)==np.shape(values),"different sampling clocks")
    return np.interp(departure,t,values,left=np.nan,right=np.nan)


def single(network, intake, export, through):
    """Two ways to estimate the end of a single-feeder channel from a true supply."""
    g = network.geometry
    _, cells = canals._intake(g,export)
    check(len(cells)==1,"ambiguous single feeder")
    cell = cells[0]
    element = g["elements"][cell]
    sign = 1. if element["down"]==intake else -1.
    junction = element["up"] if sign>0 else element["down"]
    check(not any(k["node"]==junction for k in g.get("links",[])),"unresolved storage inflow")
    ids = [j for j,k in enumerate(g["elements"])
           if cell!=j and junction in (k["up"],k["down"])]
    check(len(ids)>0,"unsupported supply")
    times,flow = columns(network,"flow",{"flow_up":[cell,*ids],"flow_down":[cell,*ids],
                                         "area":[cell]},through)
    qt,concentrations = columns(network,"quality",{k:[cell,*ids] for k in FIELDS},through)
    pos = next(i for i,n in enumerate(g["nodes"]) if n["id"]==junction)
    nt,nodes = columns(network,"nodes",{"inflow":[pos]},through)
    np.testing.assert_array_equal(qt,times)
    np.testing.assert_array_equal(nt,times)
    a,b = sign*flow["flow_up"][:,0],sign*flow["flow_down"][:,0]
    wet = (a>0)&(b>0)&(flow["area"][:,0]>0)
    speed = np.divide((a+b)*.5,flow["area"][:,0],where=wet,out=np.full(len(times),np.nan))
    length = element["end_m"]-element["start_m"]
    half = passage(times,speed,length/2)
    whole = passage(times,speed,length)
    in_down = [g["elements"][j]["down"]==junction for j in ids]
    weights = np.maximum(0.,np.where(in_down,flow["flow_down"][:,1:],-flow["flow_up"][:,1:]))
    incoming = weights.sum(axis=1)
    known = (incoming>0.)&(nodes["inflow"][:,0]<=.05*incoming)
    out = {"half_cell":{},"junction":{}}
    for k,v in concentrations.items():
        mix = np.divide((weights*v[:,1:]).sum(axis=1),incoming,where=known,out=np.full(len(times),np.nan))
        out["half_cell"][k] = sample(times,half,v[:,0])
        out["junction"][k] = sample(times,whole,mix)
    description = dict(channel=element["id"],length_m=length,junction=junction,
                       donors=[g["elements"][i]["id"] for i in ids],
                       upstream=("up" if sign>0 else "down"))
    return times,out,description


def feed(reach, name, through, *, alternatives):
    entity = next(r for r in reach.geometry["exports"] if r["name"]==name)
    slot,_ = canals._intake(reach.geometry,name)
    keys = ["export"]
    if alternatives and "pool" in entity:
        keys.extend(FIELDS)
    t,values = columns(reach,"nodes",{k:[slot] for k in keys},through)
    q = values["export"][:,0]
    check(np.isfinite(q).all() and np.all(q>=0.) and np.all(np.diff(t)==900),"invalid pumping")
    paths,description = {},{}
    if alternatives and "pool" in entity:
        paths["pool"] = {k:values[k][:,0] for k in FIELDS}
        description = dict(pool=entity["pool"])
    elif alternatives:
        knots,paths,description = single(reach,entity["node"],name,through)
        np.testing.assert_array_equal(knots,t)
    return t,q,paths,description


def lag(t, q, capacity, times):
    ix = np.searchsorted(t,times)
    np.testing.assert_array_equal(t[ix],times)
    pumped = np.cumsum(q*np.diff(t,prepend=t[0]))
    left = canal.departures(t,q,np.array([capacity]))[ix,0]
    left[pumped[ix]<capacity] = np.nan
    check(not (left>times).any(),"future donor")
    return left


def canal_rows(r, times):
    n = r.entry["elements"]
    t,values = columns(r,"quality",{k:list(range(n)) for k in FIELDS},times[-1])
    ix = np.searchsorted(t,times)
    np.testing.assert_array_equal(t[ix],times)
    return {k:v[ix] for k,v in values.items()}


def manifest(cycle):
    info = {}
    for key in ("delta","canals"):
        reach = cycle.reaches[key]
        files = sorted((d.path.name,digest(d.path.read_bytes())) for (group,_),d in reach.days.items()
                       if group in ("flow","nodes","quality"))
        info[key] = dict(geometry=reach.geometry_sha256,provider=reach.entry["flow_source"],
                         files=len(files),sha256=digest(repr(files).encode()))
    return dict(model=cycle.index["version"],issued=cycle.index["now"],
                built=cycle.index["created"],inputs=info)


def forecast(region, baseline, ours, folder, times):
    """Transport fields through the actual intake and then to each eligible segment."""
    g, groups, area = canal.geometry(canals.load(region),read(region/"canals.json"))
    ref = canal_rows(baseline.reaches["canals"],times)
    with private_version(region,folder,baseline,ours) as version:
        check(version.geometry==g==baseline.reaches["canals"].geometry, "changed route")
        channels = canal_rows(version,times)
        proof = version.entry["canal_source"]
    sites = {}
    for site,(lon,lat,name) in SITES.items():
        cells = next(s for inlet,s in zip(g["inlets"],groups,strict=True) if inlet["export"]==name)
        volume = area[cells]*[g["elements"][i]["end_m"] for i in cells]
        capacities = volume.cumsum()-.5*volume
        rt,rq,_,_ = feed(baseline.reaches["delta"],name,times[-1],alternatives=False)
        t,q,branches,route = feed(ours.reaches["delta"],name,times[-1],alternatives=True)
        points = []
        for offset,i in choose(g,cells,(lon,lat)):
            capacity = float(capacities[cells.index(i)])
            left = lag(t,q,capacity,times)
            ref_left = lag(rt,rq,capacity,times)
            predictions = {}
            for k in FIELDS:
                reference = np.where(np.isfinite(ref_left),ref[k][:,i],np.nan)
                direct = channels[k][:,i]
                np.testing.assert_array_equal(np.isfinite(direct),np.isfinite(left))
                arms = dict(reference=reference,channels=direct)
                for label,data in branches.items():
                    arms[label] = sample(t,left,data[k])
                predictions[k] = arms
            travel = (times-left)/3600.
            check(np.isfinite(travel).any(),"unknown route history")
            points.append(dict(segment=g["elements"][i]["id"],entry_offset_m=offset,
                               volume_m3=capacity,canal_travel_h=[float(np.nanmin(travel)),float(np.nanmax(travel))],
                               predictions=predictions))
        sites[site] = dict(lon=lon,lat=lat,export=name,source=route,points=points)
    return sites,proof
