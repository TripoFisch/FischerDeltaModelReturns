"""Verify archived pools, actual assembly and all near-restoration links on every start."""
from datetime import datetime,timezone
import json
import sys
import tomllib
from unittest.mock import patch

import h5py
import numpy as np
import shapely as sh

import path_water
from revised_grid import outline
from bradmoor import IN,CH,KX,KY,load_footprint
from fdmr_plugins.flooded import ground
from marsh import HERE,CASES,package,clock,save,sha


def decode(v):
    if isinstance(v,bytes):return v.decode().strip().lower()
    return v.item()


def geometry():
    _,at,utm=load_footprint()
    g=outline(at,utm,json.loads((HERE/"design-location.json").read_bytes()))
    x=json.loads((HERE/"wetland-crossing.json").read_bytes())
    m=sh.Point(*utm.transform(*x["location"]))
    return utm,g,m


def one(c):
    utm,b,m=geometry()
    region=package(c)/"region"
    p=ground.region_pools(region)
    configured=tomllib.loads(p.read_text()).get("pool",{}) if p else {}
    actual={}
    expand=path_water.expand
    def checked(net,h,op,r,on):
        assert r==region
        assert on==datetime.fromtimestamp(h.t0,timezone.utc).date()
        rivers,blocks,notes=expand(net,h,op,r,on)
        assert [n for n,_ in blocks]==net.flooded_names
        all_ground=ground.load(r,tidal_pools=False,on=on)
        def area(name,q):
            hi=utm.transform(q.lon0+q.nx*q.dx/KX,q.lat0+q.ny*q.dx/KY)
            box=sh.box(*utm.transform(q.lon0,q.lat0),*hi)
            return dict(bradmoor_distance_m=box.distance(b),montezuma_mouth_m=box.distance(m),
                        active=name in net.flooded_names,outlets=sorted(set(x[0] for x in q.breaches)))
        actual.update(date=on.isoformat(),block_names=net.flooded_names,
                      rivers=[k["reach"] for k in rivers],ground={n:area(n,a) for n,a in all_ground})
        return rivers,blocks,notes
    with patch.object(path_water,"expand",checked):
        net,run,op,specs,tf,*_=path_water.prepare(c)
    outlets={}
    nearby=set()
    for k in (*CH,512,513,529):
        a,q,*_=net.channels[net.channel_ids.index(k)]
        for j in (a,q):
            u=net.node_ids[j]
            if isinstance(u,(int,np.integer)):nearby.add(int(u))
    body=json.loads((IN/"pool_water.json").read_bytes())["pools"]
    with h5py.File(tf) as f:
        r=f["hydro"]
        names=[decode(x) for x in r["geometry/reservoir_names"][:]]
        assert names==[k.lower() for k in net.pool_names]
        assert len(names)==len(net.pools)
        for n,o in zip(names,net.pools,strict=True):
            links=[net.node_ids[v[0]] for v in o[1]]
            entry=outlets[n]=dict(links=links,common=[d for d in links if d in nearby])
            v=body.get(n,{})
            pts=v.get("points",[])
            if pts:
                shape=sh.MultiPoint(list(zip(*utm.transform(*np.asarray(pts).T))))
                entry.update(source=v["source"],vertices=len(pts),bradmoor_min_m=shape.distance(b),montezuma_mouth_m=shape.distance(m))
        def specific(tab,name):
            found=[]
            for v in r["input/"+tab][:]:
                if v[name] in nearby:
                    found.append({k:decode(v[k]) for k in v.dtype.names if k not in ("file","path")})
            return found
        attached={k:specific(k,node) for k,node in (("reservoir_connection","node"),("gate","to_node"),
                  ("boundary_flow","node"),("source_flow","node"))}
    result=dict(case=c,issue=clock(c)[0],ground_setting=sha(region/"dsm2.toml"),
                tidal_pools=p.name if p else None,configured=sorted(configured),
                configured_uncompiled=sorted(set(configured)-set(names)),nearby=sorted(nearby),
                archive_matches=True,pools=outlets,local=attached,expanded=actual,
                pool_map=sha(IN/"pool_water.json"),counts=[net.nodes,len(net.channels),len(net.pools)])
    save("inventory-"+c+".json",result)
    print(c,result["counts"],result["configured_uncompiled"],actual["block_names"],flush=True)


def collect():
    result={c:json.loads((HERE/("inventory-"+c+".json")).read_bytes()) for c in CASES}
    save("storage-inventory.json",result)


if __name__=="__main__":
    for c in sys.argv[1:]:
        if c=="collect":collect()
        else:
            assert c in CASES
            one(c)
