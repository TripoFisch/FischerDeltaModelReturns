"""Represent design geometry independently of the pressure or conductivity scores."""
import json
import sys
from zipfile import ZipFile

import numpy as np
from scipy.ndimage import label,maximum_filter,minimum_filter
from pyproj import Transformer
import shapely as sh

from marsh import MC,HERE,save,sha
from bradmoor import load_footprint,KX,KY,CH,IN,AREA_MAX,NORTH,SOUTH,EAST,WEST
from design_snap import CHANNEL,OUT,vectors
from map_survey import source
from fetch_terrain import WORK

PICKS=[
    (155,570),(165,430),(237,296),(319,278),(345,235),(390,188),
    (429,161),(463,151),(556,133),(569,128),(585,104),(597,57),
    (616,34),(651,18),(666,20),(690,36),(714,70),(717,112),(739,142),
    (770,161),(820,205),(854,232),(860,253),(833,328),(833,354),(867,383),
    (984,396),(999,403),(1003,417),(985,480),(991,510),(1038,549),
    (1093,582),(1197,703),(1210,729),(1218,809),(1204,867),(1186,905),
    (1135,963),(1115,971),(1094,967),(1074,955),(1026,783),(1018,780),
    (954,783),(937,771),(910,694),(899,683),(880,702),(859,707),
    (839,730),(835,756),(819,765),(777,848),(754,864),(715,899),
    (614,932),(598,946),(588,985),(582,990),(469,934),(406,913),
    (354,881),(349,851),(326,807),(231,782),(186,722),(169,685),
]
VARIANTS={"survey":(60,0),"shifted":(60,30),"narrow":(45,0)}
USFT=1200/3937


def outline(at,utm,design):
    t=np.array(design["transform"])
    points=[utm.transform(*at(*(np.r_[x,y,1]@t))) for x,y in PICKS]
    p=sh.Polygon(points)
    assert p.is_valid
    return p


def input_paths():
    import rasterio
    log=json.loads((WORK/"surface-full.json").read_bytes())
    f=WORK/"surface-full.tif"
    assert sha(f)==log["sha256"]
    assert sha(WORK/"zone2.json")==log["service_sha256"]
    with rasterio.Env(GDAL_CACHEMAX=8388608),rasterio.open(f) as src:
        assert src.crs.to_epsg()==6418 and src.count==1 and src.res==(5.,5.)
        np.testing.assert_allclose(src.bounds,log["bbox"],rtol=0,atol=.1)
        assert src.shape==(2500,2500)
        surface=src.read(1,masked=True).filled(np.nan)
        transform=src.transform
    surface*=USFT
    surface[(surface<-15)|(surface>30)]=np.nan
    lo=minimum_filter(surface,size=3)
    hi=maximum_filter(surface,size=3)
    flat=lo==hi
    del lo,hi
    return log,surface,flat,transform


def channel_guard(poly,utm,x,y,guard,ref):
    valid=sh.contains_xy(poly.buffer(-guard),x,y)
    count=int(valid.sum())
    assert sha(IN/"pool_water.json")==ref["source_pool_sha"]
    pools=json.loads((IN/"pool_water.json").read_bytes())["pools"]
    for b in pools.values():
        a=np.asarray(b["points"])
        if len(a):
            assert not sh.contains_xy(poly,*utm.transform(*a.T)).any()
    assert sha(IN/"extract.zip")=="f6688061a9652f22e9724947c50f14d38b72a279355635c71a6ad5d2491c406b"
    with ZipFile(IN/"extract.zip") as z:
        data=json.loads(z.read("geometry.json"))
    widths=json.loads((HERE/"bradmoor-represented.json").read_bytes())["max_width"]
    node={k["id"]:np.array(utm.transform(k["lon"],k["lat"])) for k in data["nodes"]}
    edges={}
    offsets={}
    points=sh.points(x,y)
    for row,line in zip(data["elements"],data["lines"],strict=True):
        n=row["id"]
        if n not in CH:continue
        a=sh.LineString(list(zip(*utm.transform(*np.asarray(line).T))))
        edges[n]=[row["up"],row["down"]]
        left=sh.distance(points,a)-guard-10-widths[str(n)]/2
        valid &= left>0
        offsets[n]=left
    assert len(edges)==len(CH)
    return valid,count,node,edges,offsets


def fields(dx,inside,lon,lat,utm,groups,raster):
    _,z,flat,trans=raster
    lookup=Transformer.from_crs(4326,6418,always_xy=True)
    # Regular 3 m samples within each prospective cell. The origin follows
    # the dimensions and fixed model scaling, regardless of curvature.
    step=3
    offsets=np.arange(step/2,dx,step)-dx/2
    ux,uy=np.meshgrid(offsets,offsets)
    a=lon[inside,None]+ux.ravel()/KX
    b=lat[inside,None]+uy.ravel()/KY
    x,y=utm.transform(a,b)
    c,r=np.floor(~trans*lookup.transform(a,b)).astype(int)
    assert min(c.min(),r.min())>=0 and max(c.max(),r.max())<2500
    surface=z[r,c].astype(float)
    mask={}
    for name,q in groups.items():
        sh.prepare(q)
        mask[name]=sh.contains_xy(q,x,y)
    covered=np.logical_or.reduce(list(mask.values()))
    excluded=mask["leveed"]|mask["slough"]
    openwater=mask["open"]|mask["ditch"]
    low=surface<0
    highflat=(~low)&flat[r,c]&(surface<=1.5)
    water=(low|openwater|highflat)&(surface<=1.5)
    bed=np.where(water,0.,surface)
    lowbed=np.where(water,-.3048,surface)
    usable=((excluded|~covered).mean(axis=1)<.5)
    def return_grid(values):
        field=np.full(inside.shape,np.nan)
        field[inside]=values
        return field
    report=dict(samples=surface.size,missing=np.sum(~np.isfinite(surface)),outside_classification=(~covered).sum(),
                high_flat=highflat.sum(),below_zero=low.sum(),open_or_ditch=openwater.sum(),
                assigned=water.sum(),class_loss=(~usable).sum())
    print("field",dx,report,flush=True)
    return return_grid(bed.mean(axis=1)),return_grid(lowbed.mean(axis=1)),return_grid(usable),report


def ports(design,basis,dx,keep,e,n,bed,nodes,edges):
    banks={WEST:keep&~np.roll(keep,1,axis=1),EAST:keep&~np.roll(keep,-1,axis=1),
           SOUTH:keep&~np.roll(keep,1,axis=0),NORTH:keep&~np.roll(keep,-1,axis=0)}
    results={}
    for key,d in design["positions"].items():
        origin=np.array(d["UTM10"])
        axis,normal=basis[key]
        link=CHANNEL[key]
        node=min(edges[link],key=lambda k:np.linalg.norm(nodes[k]-origin))
        options=[]
        for k,v in OUT.items():
            if v@normal<.5:continue
            dist=np.hypot(e+dx*v[0]/2-origin[0],n+dx*v[1]/2-origin[1])
            valid=banks[k]
            idx=np.where(valid,dist,np.inf).argmin()
            assert valid.flat[idx]
            options.append((dist.flat[idx],k,int(idx)))
        distance,k,i=min(options)
        xy=np.array([e.flat[i],n.flat[i]])
        delta=xy+dx*OUT[k]/2-origin
        node_m=np.linalg.norm(nodes[node]-xy)
        longshore=delta@axis
        good=distance<=2*dx and abs(longshore)<dx and node_m<1000
        results[key]=dict(cell=i,side=k,node=node,channel=link,center_utm=xy.tolist(),distance=distance,
                           along=longshore,inward=-delta@normal,alignment=OUT[k]@normal,bed=bed.flat[i],
                           node_offset=node_m,passes=bool(good))
        print(key,round(distance),round(longshore),round(node_m),good)
    return results


def measure(tag):
    dx,offset=VARIANTS[tag]
    design=json.loads((HERE/"design-location.json").read_bytes())
    old=json.loads((HERE/"bradmoor-grid.json").read_bytes())
    _,at,utm=load_footprint()
    poly=outline(at,utm,design)
    basis=vectors(design,at,utm)
    meta,groups=source(poly)
    assert meta["files"]==json.loads((HERE/"map-survey.json").read_bytes())["receipt"]["files"]
    nx=ny=int(old["nx"]*old["dx"]/dx)
    x0,y0=old["lon0"]+offset/KX,old["lat0"]+offset/KY
    j,i=np.indices((ny,nx))
    lon,lat=x0+(i+.5)*dx/KX,y0+(j+.5)*dx/KY
    assert all(g[0]>lon.max() for a in old["existing"].values() for g in a.values())
    e,n=utm.transform(lon,lat)
    inside,count,nodes,edges,clearance=channel_guard(poly,utm,e,n,.72*dx,old)
    raster=input_paths()
    log=raster[0]
    bed,deep,usable,report=fields(dx,inside,lon,lat,utm,groups,raster)
    del raster
    above=(bed>2.5)&inside
    keep=inside&(usable==1)&np.isfinite(bed)&(bed<=2.5)
    cap=int(keep.sum())
    while keep.sum()*dx**2>AREA_MAX:
        keep &= bed<bed[keep].max()
    capped=int(keep.sum())
    a,blocks=label(keep)
    keep=a==(np.bincount(a.ravel())[1:].argmax()+1)
    assert not keep[[0,-1],:].any() and not keep[:,[0,-1]].any()
    points=ports(design,basis,dx,keep,e,n,bed,nodes,edges)
    good=all(d["passes"] for d in points.values()) and len(set(d["cell"] for d in points.values()))==5
    positions={k:poly.exterior.distance(sh.Point(p["UTM10"])) for k,p in design["positions"].items()}
    assert max(positions.values())<60
    result=dict(tag=tag,nx=nx,ny=ny,lon0=x0,lat0=y0,dx=dx,survey=log,
                source_classification=sha(HERE/"map-survey.json"),inside=count,
                polygon_m2=poly.area,cut_to_rim_m=positions,under_guard=count-inside.sum(),
                clearance_m={k:v[keep].min() for k,v in clearance.items()},
                too_high=above.sum(),classes=report,cap_loss=cap-capped,connected_loss=capped-keep.sum(),
                components=blocks,active=keep.sum(),area=keep.sum()*dx**2,spots=points,admit=good,bounds={})
    for name,f,level in (("shallow",bed,0.),("lower",deep,-.3048)):
        for p in points.values():
            f.flat[p["cell"]]=level
        surface={str(s):dict(volume_m3=np.maximum(s-f[keep],0.).sum()*dx**2,
                             area_m2=(f[keep]<s).sum()*dx**2) for s in (.5,1.,1.5)}
        prism=surface["1.5"]["volume_m3"]-surface["0.5"]["volume_m3"]
        result["bounds"][name]=dict(surface=surface,prism=prism,invert=level,
                bed=[x if yes else None for x,yes in zip(f.flat,keep.flat,strict=True)])
    print(tag,count,keep.sum(),result["area"],good,[round(row["prism"]) for row in result["bounds"].values()])
    save("grid-"+tag+".json",result)


if __name__=="__main__":
    measure(sys.argv[1])
