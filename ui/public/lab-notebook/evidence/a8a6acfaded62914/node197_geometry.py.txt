"""Use the registered inlet traces with the historical 10 m Delta bed grid."""
from io import BytesIO
import json
from pathlib import Path

import h5py
import numpy as np
from pypdf import PdfReader
from pyproj import Transformer
import rasterio as rio
import shapely as sh

from axis_profile import shapes,draw,records
from bend_scales import relief,ROOT,DEM
from marsh import HERE,sha,package,save
from node197_photos import CHIPS,WORK

LINES={"east":[(872,451),(961,526),(1023,650),(1020,762),(1021,857),(1010,957),
               (1029,1045),(1022,1160)],
       "west":[(955,110),(873,128),(810,156),(810,211),(854,269),(801,340),(747,407),
               (704,491),(672,601),(654,670)],
       "gap":[(389,664),(406,719),(405,772),(410,811),(413,852)]}
NEARBY={"center":(0,0),"west":(-10,0),"east":(10,0),"north":(0,10),"south":(0,-10)}
LEVELS=(.5,1.,1.5)


def xy(key):
    bb,size=CHIPS[key if key!="gap" else "east"]
    assert (bb[2]-bb[0])/size[0]==(bb[3]-bb[1])/size[1]==.8
    return np.array([[bb[0]+.8*i,bb[3]-.8*j] for i,j in LINES[key]])


def transect(line,d):
    def pos(s):return sh.get_coordinates(sh.line_interpolate_point(line,s))[0]
    u=pos(d+20.)-pos(d-20.)
    v=np.array([-u[1],u[0]])/np.linalg.norm(u)
    return pos(d)+np.arange(-250.,251.)[:,None]*v[None,:]


def measure(z,h):
    assert len(z)==501
    valid=np.flatnonzero(~(z<h))
    if not np.isfinite(z[250]):return None,"unmapped"
    if not z[250]<h:return None,"dry"
    if not len(valid) or valid[0]>250 or valid[-1]<250:return None,"truncated"
    start=valid[valid<250][-1]+1
    stop=valid[valid>250][0]
    x=h-z[start:stop]
    assert len(x)>=1 and np.all(x>0)
    return [stop-start,x.sum(),x.min(),x.max(),h-z[250]],"supported"


def scan(line,sample):
    distance=np.arange(.15*line.length,.85*line.length+.001,10.)
    raw=sh.get_coordinates(sh.line_interpolate_point(line,np.arange(0,line.length,1.)))
    bed=sample(raw)
    cuts=np.array([sample(transect(line,d)) for d in distance])
    out={}
    for h in LEVELS:
        samples=[measure(z,h) for z in cuts]
        positive=[v for v,state in samples if v]
        d=out[str(h)]=dict(inside=float((bed<h).mean()),interior_total=len(cuts),valid=len(positive),
                            valid_rate=len(positive)/len(cuts),continuous=bool(np.all(bed<h)),
                            truncated=sum(state=="truncated" for v,state in samples),
                            num_dry=sum(state=="dry" for v,state in samples),
                            unmapped=sum(state=="unmapped" for v,state in samples),cross=samples)
        if positive:
            q=np.asarray(positive)
            d["stats"]={k:dict(min=x.min(),p10=np.quantile(x,.10),median=np.median(x),
                       p90=np.quantile(x,.90),max=x.max()) for k,x in
                      zip(("width_m","area_m2","minimum_m","maximum_m","center_m"),q.T)}
    return dict(length=line.length,offsets_m=distance,highest_m=np.nanmax(bed),
                unsupported=np.sum(~np.isfinite(bed)),levels=out)


def physical():
    archive=json.loads((HERE/"node-197-sources.json").read_bytes())
    for k in (*CHIPS,"space"):
        assert sha(HERE/archive[k]["file"])==archive[k]["sha256"]
    paper=WORK/"rd800-district.bin"
    assert sha(paper)==archive["district"]["sha256"]
    section=" ".join(PdfReader(str(paper)).pages[17].extract_text().split())
    assert "a system of siphons and pumps" in section
    print("verified imagery and source",flush=True)
    routes=records()
    original=shapes()
    g={k:draw(k,routes,*original)[1]["native"] for k in (237,238)}
    nodes={n:sh.Point(original[1][n].points[0]) for n in (196,197,198)}
    assert sha(ROOT/"dem.zip")==DEM
    crs=Transformer.from_crs(26910,4326,always_xy=True)
    network={}
    for c in ("aug19","nov19"):
        p=package(c)/("run" if c=="aug19" else "20261119T1200Z-asof")/"output/hist_fc_mss.h5"
        print(c,"archive",flush=True)
        with h5py.File(p,"r",rdcc_nbytes=512000) as f:
            inp=f["hydro/input"]
            gates=inp["gate"][:]
            def db(k):return [r for r in inp[k][:] if bytes(r["res_name"]).lower()==b"discovery_bay"]
            ports=[[int(r["node"]),r["coef_in"],r["coef_out"]] for r in db("reservoir_connection")]
            assert ports==[[197,1125.,0.],[198,1125.,1125.]]
            area=[[r["elev"],r["area"]] for r in db("reservoir_vol")]
            direct=[r["name"].decode() for r in inp["source_flow"][:] if r["node"] in (197,198)]
            attached=[r["name"].decode() for r in gates if r["to_node"] in (197,198)]
            channels=inp["channel"][:]
            block=[dict(index=k,source=r["chan_no"],up=r["upnode"],down=r["downnode"])
                  for k,r in enumerate(channels) if r["upnode"] in (197,198) or r["downnode"] in (197,198)]
            q=f["hydro/geometry/virtual_xsect"]
            print("reading narrow shape table",flush=True)
            ids=np.concatenate([q[k:k+2048]["chan_no"] for k in range(0,len(q),2048)])
            actual={}
            for r in block:
                j=r["index"]
                rows=np.flatnonzero(ids==j+1)
                s=q[int(rows[0]):int(rows[-1])+1]
                assert np.all(s["chan_no"]==j+1)
                for side,n in zip(("up","down"),(s["vsecno"].min(),s["vsecno"].max())):
                    if r[side] in (197,198):
                        a=s[s["vsecno"]==n]
                        actual[str(r["source"])+"-"+side]=dict(node=r[side],
                            level_m=a["elevation"]*.3048,width_m=a["width"]*.3048,
                            wet_m=a["wet_p"]*.3048)
            network[c]=dict(channels=block,gates=attached,direct=direct,ports_ft2=ports,
               pool_elevation_ft_area_acres=area,sections=actual)
    box=sh.GeometryCollection([sh.LineString(xy(k)) for k in LINES])
    results={}
    demfile="zip://"+str(ROOT/"dem.zip")+"!dem_delta_10m_20250312.tif"
    with rio.Env(GDAL_CACHEMAX=12000000,GDAL_NUM_THREADS="1"),rio.open(demfile) as grid:
        assert grid.crs.to_epsg()==26910
        sample,origin=relief(grid,box)
        for k in LINES:
            base=xy(k)
            point=sh.Point(base[0])
            d={"from_source":{u:point.distance(v) for u,v in nodes.items()},
               "from_axis":{u:point.distance(v) for u,v in g.items()},
               "lonlat":[crs.transform(*z) for z in base],"utm_m":base,"trials":{}}
            results[k]=d
            for name,shift in NEARBY.items():
                line=sh.LineString(base+np.array(shift)[None,:])
                r=scan(line,sample)
                d["trials"][name]=r
                tag=r["levels"]["1.0"]
                print(k,name,"wet",round(tag["inside"],3),"cross",tag["valid"],tag["interior_total"],
                     "area",round(tag.get("stats",{}).get("area_m2",{}).get("p10",0),2),flush=True)
    report=dict(dem=DEM,photos=sha(HERE/"node-197-sources.json"),traces=results,
                profile_m=["width","area","min depth","max depth","center depth"],
                sources=network,nodes={k:dict(utm=list(v.coords[0]),geographic=crs.transform(v.x,v.y))
                                       for k,v in nodes.items()})
    save("node-197-geometry.json",normalize(report))


def normalize(row):
    if isinstance(row,dict):return {str(k):normalize(v) for k,v in row.items()}
    if isinstance(row,np.ndarray):return row.tolist()
    if isinstance(row,(list,tuple)):return [normalize(v) for v in row]
    if isinstance(row,np.generic):return row.item()
    return row


if __name__=="__main__":physical()
