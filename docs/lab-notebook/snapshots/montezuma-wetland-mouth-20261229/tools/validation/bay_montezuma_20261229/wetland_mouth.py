"""Estimate the restored wetland mouth and test the mapped graph on both historical inputs."""
from datetime import datetime,timezone
import json

import h5py
import numpy as np
from shapely import Point,LineString
from scipy.ndimage import binary_erosion,label

from marsh import MC,HERE,TR,CASES,GATE,save,sha,clock,package
from fdmr_plugins.flooded import ground
from flow_truth import channels,TRANSFORM
from east_origin import photo,MOUTH,GATE as GATE_PIX,ORIENT,WORK
from terrain_paths import read_height,crossing,X,Y

def scalar(v):
    if isinstance(v,bytes):return v.decode().strip()
    return v.item()


def examine(c,number,fraction):
    folder=package(c)
    src="20261119T1200Z-asof" if c=="nov19" else "run"
    with h5py.File(folder/src/"output/hist_fc_mss.h5") as f:
        i=f["hydro/input"]
        g=f["hydro/geometry"]
        index=i["channel"][:]
        j=list(index["chan_no"]).index(number)
        row=index[j]
        nodes=[int(row["upnode"]),int(row["downnode"])]
        lengths=g["hydro_comp_point"][:]
        d=sorted(lengths[lengths["channel"]==j+1]["distance"]*.3048)
        L=row["length"]*.3048
        assert abs(d[-1]-L)<.01
        x=fraction*L
        a=g["virtual_xsect"]
        # Tiny source chunks. A full HDF5 selection can allocate hundreds
        # of MB in temporary buffers. Read small strips without omissions.
        matches=[]
        for start in range(0,len(a),3000):
            rows=a[start:start+3000]
            match=rows["chan_no"]==j+1
            if match.any():
                matches.append(rows[match].copy())
        sec=np.concatenate(matches)
        measurements=[]
        for v in sorted(set(sec["vsecno"])):
            s=sec[sec["vsecno"]==v]
            measurements.append([np.interp(level,s["elevation"]*.3048,s["width"]*.3048)
                                for level in (.5,1.,1.5)])
        def selected(dataset,by):
            records=[]
            for v in i[dataset][:]:
                if by(v):
                    records.append({n:scalar(v[n]) for n in v.dtype.names if n not in ("file","path")})
            return records
        gate=selected("gate",lambda v:v["to_node"] in nodes)
        assert [r for r in gate if r["name"]==GATE]
        extra={}
        for k in ("boundary_flow","source_flow","reservoir_connection"):
            extra[k]=selected(k,lambda v:v["node"] in nodes)
        extra["transfer"]=selected("transfer",lambda v: any(scalar(v[u+"_identifier"]) in nodes+list(map(str,nodes)) for u in ("from","to")))
        pools=[scalar(k) for k in g["reservoir_names"][:]]
        stations=json.loads((TR/(c+"-flags.json")).read_bytes())
        loc={v["site"]:v["x"] for v in stations.values() if v["channel"]==number}
        date=datetime.fromtimestamp(clock(c)[0],timezone.utc).date()
        extra["ground"]=[dict(name=n,origin=[b.lon0,b.lat0],meters=[b.dx*b.nx,b.dx*b.ny])
                         for n,b in ground.load(folder/"region",on=date)]
        return dict(endpoints=nodes,above_gate=bool(nodes[1]==418),length_m=L,x_m=x,end_m=L-x,
                    adjacent_node_allowed=bool(min(x,L-x)<=1000),
                    computation_m=d,nearest_computation_m=min(d,key=lambda v:abs(x-v)),
                    widths_m=measurements,pools=pools,connections=extra,gates=gate,samples=loc)


def paths(z):
    r={}
    for h in (1.5,1.,.5):
        dst=r[str(h)]={}
        for length in (40,25):
            v=dst[str(length)]={}
            for i in (3,5):
                clipped=(abs(Y[:,None])<=length)&(abs(X[None,:])<=60)
                ids,_=label(clipped&binary_erosion(z<h,iterations=i))
                names=(set(ids[Y==-length].ravel())&set(ids[Y==length].ravel()))-{0}
                v[str(i)]=len(names)
    return r


def main():
    photo_log=json.loads((WORK/"east-photos.json").read_bytes())
    assert len(photo_log)==2 and all(sha(WORK/f)==r["sha256"] for f,r in photo_log.items())
    ll=photo()
    p=lambda u:np.array(TRANSFORM(*ll(*u)))
    a,b=[p(x) for x in ORIENT]
    tangent=(b-a)/np.linalg.norm(b-a)
    n=np.array([tangent[1],-tangent[0]])
    q=p(MOUTH)
    point=Point(q)
    axes=channels()
    nearest=sorted(axes,key=lambda k:axes[k][1].distance(point))[:6]
    arm=nearest[0]
    line=axes[arm][1]
    frac=line.project(point,normalized=True)
    paths_at={"axis":line.distance(point),"first":line.length*frac,"second":line.length*(1-frac)}
    record=dict(photos=photo_log,location=ll(*MOUTH),mouth_pixels=MOUTH,gate_pixels=GATE_PIX,
                gate=ll(*GATE_PIX),straight_gate_m=np.linalg.norm(p(GATE_PIX)-q),
                nearest={k:dict(offset_m=axes[k][1].distance(point),reach=axes[k][0]) for k in nearest},
                first=arm,fraction=frac,drawn_m=paths_at,normal=n.tolist(),tangent=tangent.tolist())
    print(arm,paths_at,flush=True)
    archive=json.loads((WORK/"mwet-source.json").read_bytes())
    assert archive["sha256"]==sha(WORK/"mwet-native.tif")
    # read_height uses an existing name, here mwet-native.tif.
    z,surface=read_height("mwet",archive,q,(tangent,n))
    test=crossing(z)
    result=record["relief"]=dict(source=archive,surface=surface,straight=test,winding=paths(z))
    print("crossings",test["passes"],result["winding"]["1.5"])
    cases=record["cases"]={c:examine(c,arm,frac) for c in ("aug19","nov19")}
    section=record["starts"]={}
    for c in CASES:
        k="nov19" if c=="nov19" else "aug19"
        assert package(c)==package(k)
        when=datetime.fromtimestamp(clock(c)[0],timezone.utc).date()
        actual=[dict(name=n,origin=[b.lon0,b.lat0],meters=[b.dx*b.nx,b.dx*b.ny])
                for n,b in ground.load(package(c)/"region",on=when)]
        stations=json.loads((TR/(c+"-flags.json")).read_bytes())
        loc={v["site"]:v["x"] for v in stations.values() if v["channel"]==arm}
        assert actual==cases[k]["connections"]["ground"] and loc==cases[k]["samples"]
        section[c]=dict(input_geometry=k,flags=sha(TR/(c+"-flags.json")),blocks_match=True,samples_match=True)
    item=cases[CASES[0]]
    print({k:v for k,v in item.items() if k not in ("widths_m","computation_m")})
    print(np.min(item["widths_m"],axis=0),np.max(item["widths_m"],axis=0))
    record["ceiling_m3"]=500*4046.8564224
    record["ideal_m3s"]=np.pi*record["ceiling_m3"]/(3600*12.4206012)
    save("wetland-crossing.json",record)


if __name__=="__main__":
    main()
