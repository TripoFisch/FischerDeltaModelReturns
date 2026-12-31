"""Reconstruct both canal payloads using only the corresponding archived Delta issue."""
import argparse
import json
from pathlib import Path
import tempfile

import numpy as np

from fdmr_plugins import canal
from fdmr_runner import canals
from fdmr_runner.native import Cycle
from fdmr_runner.native.reach import Reach

from support import BEGIN, END, decode, digest, future, need, save

FIELDS = ("ec","salinity","temperature","ssc")
T = np.arange(BEGIN+2700, END+1,3600)


def archive(path, cycle, destination):
    source = cycle.reaches["delta"]
    destination.mkdir(mode=0o700)
    save(destination/"reach.json",source.entry)
    for sub in ("geometry","delta"):
        (destination/sub).symlink_to((path/sub).resolve(),target_is_directory=True)
    return destination


def series(r, group, names):
    frames = list(future(r,group))
    t = np.concatenate([np.asarray(d.layout.times)[mask] for d,mask in frames])
    np.testing.assert_array_equal(t,T)
    rows = [decode(d,mask,names) for d,mask in frames]
    return {k:np.vstack([frame[k][:,0] for frame in rows]).astype(float) for k in names}


def pumping(reach, labels):
    times, arrays, inputs = [],[],{}
    positions = [canals._intake(reach.geometry,k)[0] for k in labels]
    for (group, date), day in sorted(reach.days.items()):
        if group != "nodes":
            continue
        raw = day.path.read_bytes()
        layout = day.layout
        col = layout.column("export")
        times.extend(layout.times)
        arrays.append(col.decode(layout.raw(raw,col)[:,0,positions]))
        inputs[date] = dict(nodes=digest(raw),
                quality=digest(reach.days["quality",date].path.read_bytes()))
    t = np.asarray(times)
    q = np.vstack(arrays).astype(float)
    need(np.isfinite(q).all() and np.all(np.diff(t)==900), "unusable export")
    return t,np.maximum(0.,q),inputs


def changes(x,y,mask):
    valid = np.isfinite(x)&np.isfinite(y)&mask
    d = x[valid]-y[valid]
    return dict(samples=len(d), unsupported=int(mask.size-valid.sum()),
                rms=float(np.sqrt(np.mean(d**2))) if len(d) else None,
                maximum=float(np.max(abs(d))) if len(d) else None,
                mean=float(d.mean()) if len(d) else None)


def evaluate(region, source, actual, alt):
    before = actual.reaches["canals"]
    geom, members, area = canal.geometry(canals.load(region),json.loads((region/"canals.json").read_bytes()))
    labels = [s["export"] for s in geom["inlets"]]
    need(geom==alt.geometry==before.geometry, "canal geometry changed")
    network = source.reaches["delta"]
    t,q,inputs = pumping(network,labels)
    at = np.searchsorted(t,T)
    np.testing.assert_array_equal(t[at],T)
    retained = {k:fields for k,fields in alt.entry.items() if k in ("flow_source","quality_fields","now","time")}
    result = dict(source=network.geometry_sha256, dates=inputs, delivered=retained,
                  at=T.tolist()[0], missing=sorted(set(before.entry["quality_fields"])-set(alt.entry["quality_fields"])))
    files = {}
    for group in ("flow","quality","nodes"):
        for day,_ in future(alt,group):
            ref = before.days[group,day.path.name[:10]]
            files[day.path.name] = dict(archived=digest(ref.path.read_bytes()), rebuilt=digest(day.path.read_bytes()))
    result["files"] = files
    result["byte_matches"] = sum(r["archived"]==r["rebuilt"] for r in files.values())
    data = {}
    for r,label in ((before,"archived"),(alt,"rebuilt")):
        data[label] = dict(**series(r,"quality",FIELDS),**series(r,"flow",["flow_up","flow_down"]),
                           **series(r,"nodes",["inflow"]))
    reference, rebuilt = data["archived"],data["rebuilt"]
    need(np.array_equal(rebuilt["flow_up"],rebuilt["flow_down"]), "change along canal")
    node_index = {p["id"]:i for i,p in enumerate(geom["nodes"])}
    endpoints = {}
    for j,positions in enumerate(members):
        export = labels[j]
        node = node_index[geom["inlets"][j]["node"]]
        volume = np.array([geom["elements"][i]["end_m"] for i in positions])*area[positions]
        to = volume.cumsum()-volume*.5
        moved = np.cumsum(q[1:,j]*np.diff(t))[at-1]
        known = moved[:,None]>=to
        residual = rebuilt["inflow"][:,node]-q[at,j]
        # Re-encoding on a different range introduces bounded absolute noise.
        need(np.max(abs(residual))<=.005,"wrong pumping source")
        np.testing.assert_allclose(rebuilt["flow_up"][:,positions],
                        np.broadcast_to(q[at,j,None],known.shape),rtol=0.,atol=.005)
        export_record=next(item for item in network.geometry["exports"] if item["name"]==export)
        endpoints[export]=dict(cells=len(positions),hours=len(T),network_record=export_record,
             section_m3=float(volume.sum()),wet_history_at_first_m3=float(moved[0]),
             unsupported=int((~known).sum()),total=known.size,
             zero_pumping=int((q[at,j]==0.).sum()), minimum_m3_s=float(q[at,j].min()),
             maximum_m3_s=float(q[at,j].max()),inlet_residual_max_m3_s=float(abs(residual).max()),
             flow_delta=changes(rebuilt["inflow"][:,node],reference["inflow"][:,node],np.ones(len(T),bool)),
             quality_delta={field:changes(rebuilt[field][:,positions],reference[field][:,positions],known)
                            for field in FIELDS})
    result["outlets"] = endpoints
    return result


def run(region,cycle,destination):
    actual = Cycle(cycle)
    records = {}
    for key,location in (("reference",cycle), ("sturgeon",cycle/"versions/ours")):
        source = Cycle(location)
        with tempfile.TemporaryDirectory(dir=destination.parent) as name:
            scratch = Path(name)
            local = archive(location,source,scratch/"donor")
            out = canals.publish(region,local,scratch/"new")
            fresh = Reach(out,source.index,json.loads((out/"reach.json").read_bytes()))
            record = evaluate(region,source,actual,fresh)
        print(key,record["byte_matches"],record["missing"],flush=True)
        if key=="reference":
            need(record["byte_matches"]==45,"reference replay failed")
        for label,s in record["outlets"].items():
            print(label,s["minimum_m3_s"],s["maximum_m3_s"],s["unsupported"],s["total"],
                  s["flow_delta"]["maximum"],[q["rms"] for q in s["quality_delta"].values()])
        records[key] = record
    save(destination,records)


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("region",type=Path)
    p.add_argument("cycle",type=Path)
    p.add_argument("new_report",type=Path)
    args=p.parse_args()
    run(args.region,args.cycle,args.new_report)
