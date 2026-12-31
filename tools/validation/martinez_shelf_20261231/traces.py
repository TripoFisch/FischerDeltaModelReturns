"""Independent hydrographic tracks, coverage and orientation checks at Martinez."""
from contextlib import ExitStack
from hashlib import sha256
import json
from pathlib import Path
import sys

import numpy as np
from pyproj import Transformer

from catalog import LON,LAT
from fdmr_runner.exchange import Mesh
from quality import identify,load_tables,source
from sections import Survey,MSL,stats

METERS_PER_DEGREE=np.array([111120*np.cos(np.radians(LAT)),111120])
LONLAT=np.array([LON,LAT])
ANGLE=np.radians(60.)
AXES=np.array([[np.sin(ANGLE),np.cos(ANGLE)],[-np.cos(ANGLE),np.sin(ANGLE)]])
FOOT=1200./3937.


def load(p):
    return json.loads(p.read_bytes())


def metadata(folder):
    checks={}
    windows={}
    for receipt in ("catalog","survey","sensor","orientation"):
        manifest=load(folder/(receipt+".json"))
        for name,record in manifest.items():
            path=folder/(name if receipt=="sensor" else name+".json")
            assert sha256(path.read_bytes()).hexdigest()==record["sha256"]
            checks[path.name]=record
            if name.startswith(("head","short")):
                rows=load(path)["data"]
                windows[name]=dict(first=rows[0]["time"],last=rows[-1]["time"],
                                   **{key:stats(np.array([float(r[key]) for r in rows]))
                                      for key in ("h","p","r","d")})
    dat=load(folder/"datums.json")
    assert dat["units"]=="meters"
    values={v["name"]:v["value"] for v in dat["datums"]}
    msl=values["MSL"]-values["NAVD88"]
    mllw=values["MLLW"]-values["NAVD88"]
    image_axis=np.degrees(np.arctan2(779-408,389-174))
    report=dict(sources=checks,header=windows,wharf_degrees=float(image_axis),
                axis_pixels=[[408,389],[779,174]],epoch=dat["epoch"],water_level_navd88_m=msl,
                lower_low_water_navd88_m=mllw,msl_vs_gate_m=msl-MSL)
    return report


def soundings(folder):
    records=[r for p in sorted(folder.glob("soundings*.json")) for r in load(p)["features"]]
    records.sort(key=lambda r:r["attributes"]["OBJECTID"])
    g=np.array([[r["geometry"]["x"],r["geometry"]["y"]] for r in records])
    data=np.array([[r["attributes"][k] for k in ("OBJECTID","X","Y","Z")] for r in records])
    assert len(np.unique(data[:,0]))==len(g)==load(folder/"count3.json")["count"]
    assert all(r["attributes"]["source"]=="USACE" for r in records)
    assert np.all(np.isfinite(g)) and np.all(np.isfinite(data))
    xy=(g-LONLAT)*METERS_PER_DEGREE
    _,first=np.unique(data[:,1:],axis=0,return_index=True)
    retain=np.zeros(len(data),bool)
    retain[first]=True
    places,counts=np.unique(g,axis=0,return_counts=True)
    duplicates=g[np.flatnonzero(~retain)]
    # Full XYZ duplicates are distinct from repeated positions at different elevations.
    _,index,inverse=np.unique(g[retain],axis=0,return_index=True,return_inverse=True)
    mean_z=np.bincount(inverse,data[retain,3])/np.bincount(inverse)
    assert len(places)==len(mean_z) and np.array_equal(g[retain][index],places)
    projections={}
    for code in (2226,2227):
        transform=Transformer.from_crs(4326,code,always_xy=True)
        coords=np.array(transform.transform(*g.T)).T
        projections[code]=stats(np.linalg.norm(coords-data[:,1:3],axis=1)*FOOT)
    return (xy@AXES.T,data,retain,places,mean_z,
            dict(records=len(records),unique_xyz=len(first),unique_xy=len(places),
                 extra_xyz_copies=len(duplicates),repeated_xy=int((counts>1).sum()),
                 dates=sorted({r["attributes"]["Date_Data_Refers_To"] for r in records}),
                 horizontal_residual_m=projections))


def segments(uv,data,keep,gap):
    # Preserve gaps even after collapsing repeated runs.
    i=np.flatnonzero(keep)
    dist=np.linalg.norm(np.diff(uv[i],axis=0),axis=1)
    splits=np.flatnonzero((dist>gap)|(np.diff(data[i,0])>1))+1
    return np.split(i,splits)


def transitions(uv,elevation,cut):
    """Brackets only between consecutive soundings. No extrapolated crossing."""
    a,b=elevation[:-1],elevation[1:]
    hits=np.flatnonzero((a<cut)!=(b<cut))
    if not len(hits):
        return None
    # Pick the crossing closest to the chart section's nominal beam centre.
    t=(cut-a[hits])/(b[hits]-a[hits])
    at=uv[hits]+t[:,None]*(uv[hits+1]-uv[hits])
    near=np.argmin(abs(at[:,1]-65.01))
    selected=at[near]
    j=hits[near]
    return dict(n=len(hits),along_m=selected[0],cross_m=selected[1],
                bracket_m=sorted([uv[j,1],uv[j+1,1]]))


def nearest(uv,point):
    """Only publish separation, keeping actual sounding records in the source cache."""
    return dict(distance_m=float(np.min(np.linalg.norm(uv-point,axis=1))))


def chart_checks(atlas,tables,places,mean_z):
    values,keys=identify(atlas,*places.T)
    rows=source(tables,keys,values[:,2])
    measured=np.array([r.get("bathy_coverage")=="1" for r in rows])
    assert np.all(np.isfinite(values[:,0]))
    results={}
    for name,k in (("measured",measured),("other",~measured)):
        cols=values[k,0]
        results[name]=dict(n=len(cols))
        for units,factor in (("feet",FOOT),("metres",1.)):
            delta=mean_z[k]*factor-cols
            results[name][units]=dict(bias=float(np.mean(delta)),median_abs=float(np.median(abs(delta))),
                                     rmse=float(np.sqrt(np.mean(delta**2))),
                                     percentile90_abs=float(np.percentile(abs(delta),90)))
    return results

def traces(uv,data,keep,atlas,water,gap):
    segments_out=[]
    for indices in segments(uv,data,keep,gap):
        p=uv[indices]
        z=data[indices,3]*FOOT
        x,y=np.ptp(p,axis=0)
        active=bool(y>=200 and y>2*x and len(p)>=30)
        report=dict(n=len(p),along_range_m=[p[:,0].min(),p[:,0].max()],
                    cross_range_m=[p[:,1].min(),p[:,1].max()],cross_channel=active,
                    nearest_m=nearest(p,np.array([0.,65.01]))["distance_m"])
        if active:
            report["crossings"]={}
            for d in (8.,9.189,10.):
                cut=MSL-d
                found=transitions(p,z,cut)
                label=dict(under_local_msl_m=water-cut,sounded=found)
                if found is not None:
                    along=found["along_m"]
                    step=np.arange(np.floor(p[:,1].min()),np.ceil(p[:,1].max())+1.)
                    # Compare chart and soundings at the same along-wharf offset.
                    line=np.c_[np.full(len(step),along),step]
                    lonlat=LONLAT+line@AXES/METERS_PER_DEGREE
                    tile,_=identify(atlas,*lonlat.T)
                    if np.isfinite(tile[:,0]).all():
                        match=transitions(line,tile[:,0],cut)
                        label["chart"]=match
                        if match:
                            label["difference_m"]=found["cross_m"]-match["cross_m"]
                report["crossings"][str(d)]=label
        segments_out.append(report)
    return segments_out


def study(folder,atlas,tables,mesh,triangle):
    report=metadata(folder)
    msl=report["water_level_navd88_m"]
    uv,data,keep,places,mean_z,summary=soundings(folder)
    report["support"]=summary
    report["comparison"]=chart_checks(atlas,tables,places,mean_z)
    report["nominal"]=traces(uv,data,keep,atlas,msl,25.)
    report["narrow"]=traces(uv,data,keep,atlas,msl,10.)
    def locate(bearing):
        theta=np.deg2rad(bearing)
        new=np.array([np.sin(theta),np.cos(theta)])*65.01
        return nearest(uv[keep],AXES@new)
    report["bearing_sensitivity"]={str(a):locate(a) for a in [315,325,326.8,330,335,345]}
    anchors={"pier":np.zeros(2)}
    for node in triangle:
        loc=np.array([mesh.lon[node],mesh.lat[node]])
        anchors[str(node)]=((loc-LONLAT)*METERS_PER_DEGREE)@AXES.T
    report["fixed_points"]={name:dict(point_m=at.tolist(),
                            **nearest(uv[keep],at)) for name,at in anchors.items()}
    return report


if __name__=="__main__":
    root,dest=map(Path,sys.argv[1:3])
    folder=root.parent/"martinez219"
    prior=root.parent/"layers219"
    geo=load(prior/"atlas.json")
    tables,_=load_tables(prior)
    layers=Path(__file__).resolve().parents[1]/"bay_current_layers_20261231"
    nodes=load(layers/"patch.json")["s06010"]["bin"]["nodes"]
    mesh=Mesh(root/"bay/sf-bay-delta/published/20261230T2100Z","bay")
    with ExitStack() as stack:
        atlas=Survey(prior,geo,stack)
        report=study(folder,atlas,tables,mesh,nodes)
    encoded=json.dumps(report,indent=2,allow_nan=False)
    with dest.open("x") as fp:
        fp.write(encoded+"\n")
