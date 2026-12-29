"""Position discharge outlets, network routes and the modeled source flows at both sites."""
from collections import defaultdict
from dataclasses import asdict
from pathlib import Path
import json

import h5py
import numpy as np
from shapely import Point,box
from pyproj import Transformer
from fdmr_plugins.dsm2 import operate
from fdmr_plugins.dsm2.fields import tidefile_start,interval_s

from flow_truth import channels,TRANSFORM
from marsh import HERE,MC,CASES,clock,package,save,sha
from western_air import URL,WORK

# Fairfield–Suisun discharge permit R2-2025-0028, page 1, effective February 1, 2026.
PERMIT={"001":(-122.0581,38.2090),"002":(-122.0663,38.2141),"003":(-122.0592,38.2097),
        "005":(-122.0590,38.2336),"006":(-122.0731,38.2117)}
OUTFALLS=("goodyear_sl","morrow_c_line_outfall","morrow_m_line_outfall","morrow_sys_intake")


def network():
    geo=channels()
    bounds=box(*TRANSFORM(-122.14,38.09),*TRANSFORM(-122.015,38.24))
    local={k:v[0] for k,v in geo.items() if v[1].intersects(bounds) and isinstance(k,int)}
    # Include the four control faces even when their channels fall just
    # outside the photographic window used to select neighboring reaches.
    for k in (473,537,539,542):local[k]=geo[k][0]
    permit={}
    for k,ll in PERMIT.items():
        p=Point(TRANSFORM(*ll))
        def gap(j):return p.distance(geo[j][1])
        closest=min(local,key=gap)
        permit[k]=dict(point=ll,channel=closest,distance_m=gap(closest))
    print(len(local),"channels",permit)
    return geo,local,permit


def paths(local):
    graph=defaultdict(list)
    accepted=json.loads((HERE/"west-gauge-map.json").read_bytes())
    for k,r in local.items():
        u,d=r["up"],r["down"]
        if k in (474,476):
            key="SNC" if k==476 else "CYG"
            x=accepted[key]["agency"]["neighbors"][0]
            assert (x["channel"],x["up"],x["down"])==(k,u,d)
            segments=[(u,key,x["model_m"]),(key,d,x["remaining_m"])]
        else:segments=[(u,d,r["end_m"]-r["start_m"])]
        for a,b,L in segments:
            graph[a].append((b,L,k))
            graph[b].append((a,L,k))
    routes=[]
    def step(seq,channels,length):
        if length>15000:return
        if seq[-1]=="CYG":
            routes.append(dict(nodes=seq,channels=channels,distance_m=length))
            return
        for v,L,k in graph[seq[-1]]:
            if v not in seq:step(seq+[v],channels+[k],length+L)
    step(["SNC"],[],0.)
    terminal=sorted(n for n in graph if len(graph[n])==1)
    return sorted(routes,key=lambda x:x["distance_m"]),terminal,sorted(int(n) for n in graph if isinstance(n,int))


def observe(c,local,nodes):
    pkg=package(c)
    file=pkg/("20261119T1200Z-asof" if c=="nov19" else "run")/"output/hist_fc_mss.h5"
    tb=operate.tables(file)
    structure={g.name:asdict(g) for g in tb.gates if g.name in OUTFALLS}
    assert len(structure)==4
    s,e=clock(c)
    with h5py.File(file) as f:
        h=f["hydro"]
        q=h["data/channel flow"]
        t0=tidefile_start(q.attrs["start_time"][0])
        dt=int(interval_s(q.attrs["interval"][0]))
        assert dt==300 and (s-t0)%dt==0 and (e-t0)%dt==0
        ix=slice((s-t0)//dt+1,(e-t0)//dt+1)
        rows=h["input/channel"][:]
        order={int(row["chan_no"]):j for j,row in enumerate(rows)}
        external=h["geometry/qext"][:]
        given={}
        for r in h["geometry/node_flow_connections"][:]:
            if r["flow_type"].decode().strip().lower()!="qext" or r["ext_node_no"] not in nodes:continue
            j=int(r["flow_index"])-1
            name=external[j]["name"].decode().strip().lower()
            assert name not in given
            given[name]=(int(r["ext_node_no"]),j)
        def stats(v):
            assert len(v)==(e-s)//dt and np.isfinite(v).all()
            return dict(count=len(v),mean=float(v.mean()),minimum=float(v.min()),maximum=float(v.max()),
                        abs_mean=float(abs(v).mean()),positive=int((v>0).sum()),negative=int((v<0).sum()))
        records={}
        # Sequential slabs avoid repeated decompression of the same time chunks.
        L=ix.stop-ix.start
        keys=sorted(k for k in local if k in order)
        external_data=np.empty((L,len(given)))
        ends=np.empty((L,len(keys),2))
        for a in range(0,L,96):
            b=min(a+96,L)
            selected=slice(ix.start+a,ix.start+b)
            external_data[a:b]=h["data/inst qext flow"][selected,:][:,[j for n,j in given.values()]]
            ends[a:b]=q[selected,:,:][:,[order[j] for j in keys],:]
        for i,(name,(nid,j)) in enumerate(given.items()):
            records[name]=dict(node=nid,cfs=stats(external_data[:,i]))
        first={}
        for i,k in enumerate(keys):
            row=rows[order[k]]
            assert row["upnode"]==local[k]["up"] and row["downnode"]==local[k]["down"]
            first[k]=dict(up=stats(ends[:,i,0]),down=stats(ends[:,i,1]))
        print(c,"flows",len(first),"omitted",sorted(set(local)-set(keys)),"extra",
              [n for n in given if not n.startswith("dicu")])
        return dict(controls=structure,external=records,channel_flow_cfs=first,
                    clock=[s,e,dt],omitted=sorted(set(local)-set(keys)))


def main():
    source=json.loads((WORK/"western-marsh.json").read_bytes())
    assert source["url"]==URL and source["sha256"]==sha(WORK/"western-marsh.jpg")
    geo,local,permit=network()
    routes,dead,nodes=paths(local)
    print("routes",len(routes),routes[:2],"boundary",dead)
    data={c:observe(c,local,nodes) for c in CASES}
    save("western-connectivity.json",dict(photo=source,permit=permit,local=local,routes=routes,
                                          truncated_endpoints=dead,stations=nodes,starts=data))


if __name__=="__main__":
    main()
