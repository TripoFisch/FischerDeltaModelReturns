"""Quantify angle, support and scale sensitivity on fixed model centerlines."""
from collections import Counter
import json
from pathlib import Path
from unittest.mock import patch

import numpy as np
from zipfile import ZipFile
import os
import shapely as sh

import marsh_axis as axis
ROOT=Path(os.environ['RESEARCH'])/'input'
from marsh import HERE,save,sha

DEM="6cdda568e4d5ecd7d42d3c425a1e108fe487417eb8ca6b13319e967df3c7d06a"
EXTRACT="f6688061a9652f22e9724947c50f14d38b72a279355635c71a6ad5d2491c406b"
REACHES=(*axis.REACHES,470,465,474,476,463,462,477)
SCALES=(.5,.75,1.,1.5,2.)
ORIGINS=(0.,.25,.5,.75)
LEVELS=(.5,1.,1.5)
G=9.80665


def channels():
    # Match flow_truth.channels without importing the full replay stack.
    # The digest check precedes calling this routine.
    from pyproj import Transformer
    utm=Transformer.from_crs(4326,26910,always_xy=True).transform
    with ZipFile(ROOT/"extract.zip") as z:
        assert z.getinfo("geometry.json").file_size<45_000_000
        data=json.loads(z.read("geometry.json"))
    nodes={v["id"]:sh.Point(utm(v["lon"],v["lat"])) for v in data["nodes"]}
    records={}
    for item,xy in zip(data["elements"],data["lines"],strict=True):
        if len(xy)<2:continue
        line=sh.LineString(list(zip(*utm(*np.array(xy).T))))
        point=nodes[item["up"]]
        if sh.Point(line.coords[-1]).distance(point)<sh.Point(line.coords[0]).distance(point):
            line=sh.LineString(line.coords[::-1])
        records[item["id"]]=(dict(width_m=item.get("width_m")),line)
    return records


def sections():
    # Invoke the prior, paired width interpolation under an in-memory
    # replacement of its output, keeping the earlier files unchanged.
    data={}
    def collect(n,d):
        assert n=="marsh-hydraulic-tables.json"
        data.update(d)
    with patch.object(axis,"REACHES",REACHES),patch.object(axis,"save",collect):
        axis.tables()
    return data


def relief(dem,line):
    from rasterio.windows import from_bounds
    l,b,r,t=line.bounds
    win=from_bounds(l-600,b-600,r+600,t+600,transform=dem.transform).round_offsets().round_lengths()
    assert win.width*win.height<=16_000_000
    z=dem.read(1,window=win,masked=True,boundless=True).filled(np.nan)
    trans=dem.window_transform(win)
    assert trans.a==10. and trans.e==-10. and trans.b==trans.d==0.
    def sample(xy):
        xy=np.asarray(xy)
        i=np.floor((xy[:,0]-trans.c)/trans.a).astype(int)
        j=np.floor((xy[:,1]-trans.f)/trans.e).astype(int)
        if i.min()<0 or i.max()>=z.shape[1] or j.min()<0 or j.max()>=z.shape[0]:
            raise ValueError("unsupported extent")
        val=z[j,i]
        return np.where((val>=-80)&(val<=100),val,np.nan)
    return sample,(trans.c,trans.f)


def line_samples(u,v,origin):
    """Sample every traversed cell interior and the edges, plus every 5 m."""
    delta=v-u
    cuts=[np.linspace(0,1,max(2,int(np.ceil(np.linalg.norm(delta)/5))+1))]
    for j in (0,1):
        if abs(delta[j])<1.e-9:continue
        p=(u[j]-origin[j])/10
        q=(v[j]-origin[j])/10
        edges=np.arange(np.floor(min(p,q))+1,np.ceil(max(p,q)))
        cuts.append((edges-p)/(q-p))
    knots=np.unique(np.concatenate(cuts))
    return u+np.outer(np.r_[knots,.5*(knots[1:]+knots[:-1])],delta)


def probes(line,other,sample,width,xy):
    pts=sh.points(xy)
    projected=sh.distance(pts,line)
    return dict(bed=sample(xy),off=projected>width/2.,
                other=sh.distance(pts,other)+1.e-6<projected)


def centers(line,u,start,span):
    a=np.maximum(start,u-span/2)
    b=np.minimum(line.length,u+span/2)
    x=np.linspace(a,b,11)
    y=sh.line_interpolate_point(line,x.ravel())
    return sh.get_coordinates(y).reshape((11,len(u),2)).mean(axis=0)


def state(probed,begins,lev):
    def group(x):return np.logical_or.reduceat(x,begins)
    reasons=dict(missing=group(~np.isfinite(probed["bed"])),dry=group(probed["bed"]>=lev),
                 different=group(probed["other"]),off=group(probed["off"]))
    bad=np.logical_or.reduce(list(reasons.values()))
    return ~bad,{k:int(v.sum()) for k,v in reasons.items()}


def trial(line,other,sample,origin,width,start,scale,fraction,fixed,domain):
    step=width*scale
    x=np.arange(start+fraction*step,line.length+.0001,step)
    if len(x)<3:return dict(count=0,scale=scale,fraction=fraction),{}
    y=centers(line,x,start,width if fixed else step)
    dif=np.diff(y,axis=0)
    d=np.linalg.norm(dif,axis=1)
    direction=dif/np.maximum(1.e-12,d)[:,None]
    a,b=direction[:-1],direction[1:]
    rot=np.arctan2(a[:,0]*b[:,1]-a[:,1]*b[:,0],(a*b).sum(axis=1))
    arrays=[line_samples(l,r,origin) for l,r in zip(y[:-1],y[1:])]
    positions=np.vstack(arrays)
    p=probes(line,other,sample,width,positions)
    roots=np.cumsum([0]+[len(v) for v in arrays[:-1]])
    c=probes(line,other,sample,width,y)
    out=dict(scale=scale,fraction=fraction,n_centers=len(y),count=len(rot),unfiltered=np.sum(np.sin(rot)**2),
             under_3_cells=bool(step<30),level={})
    fields={}
    for level in LEVELS:
        key=str(level)
        eligible,bad=state(p,roots,level)
        wet,_=state(c,np.arange(len(y)),level)
        eligible&=d>1.e-6
        mask=eligible[:-1]&eligible[1:]
        assert not np.any(eligible&(~wet[:-1]|~wet[1:]))
        selected=rot[mask]
        weight=np.sin(selected)**2
        out["level"][key]=dict(wet_centers=int(wet.sum()),segments=int(eligible.sum()),
              rejection=bad,total_turns=len(rot),valid=len(selected),fraction=len(selected)/len(rot),
              chord_m=d[eligible].sum(),raw=weight.sum(),adjusted=weight.sum()/scale,
              total=abs(selected).sum(),signed=selected.sum(),curvature=np.sum(selected**2)/scale,
              max_angle_deg=np.degrees(np.max(abs(selected))) if len(selected) else None)
        # Uniform along-axis integration over common internal intervals.
        # Use the actual center distance for every support position.
        index=np.floor((domain-x[1])/step+.5).astype(int)
        keep=(index>=0)&(index<len(mask))
        ids=index[keep]
        val=np.full(len(domain),np.nan)
        val[keep]=np.where(mask[ids],width*(rot[ids]/step)**2,np.nan)
        fields[key]=val
    return out,fields


def spread(values):
    return np.ptp(values)/np.mean(values) if len(values) and min(values)>0 else None


def digest(records,fields,ds,dem_width):
    trial={}
    for level in LEVELS:
        l=str(level)
        has=all(l in r for r in fields)
        common=None
        if has:
            values=np.array([r[l] for r in fields])
            overlap=np.isfinite(values).all(axis=0)
            if overlap.any():
                common=values[:,overlap].sum(axis=1)*ds
        count=len(common) if common is not None else 0
        by=[]
        for i,k in enumerate(SCALES):
            these=[r for r in records if r["scale"]==k]
            good=[r["level"][l] for r in these if r["count"]>0]
            if len(good)!=len(ORIGINS):
                by.append(dict(scale=k,screen=False,missing=True))
                continue
            a=[r["curvature"] for r in good]
            ready=all(r["fraction"]>=.8 and r["valid"]>=4 and r["curvature"]>0 for r in good)
            by.append(dict(scale=k,screen=ready,supported_mean=np.mean([r["fraction"] for r in good]),
             supported_min=min(r["fraction"] for r in good),minimum_count=min(r["valid"] for r in good),
             raw=np.mean([r["raw"] for r in good]),adjusted=np.mean([r["adjusted"] for r in good]),
             curvature=np.mean(a),offset_range=spread(a),
             common=np.mean(common[i*4:i*4+4]) if count else None))
        scale_spread=spread([z["curvature"] for z in by]) if all("curvature" in z for z in by) else None
        common_spread=spread([z["common"] for z in by]) if count else None
        ok=(all(z["screen"] and z["offset_range"] is not None and z["offset_range"]<=.25 for z in by)
            and scale_spread is not None and scale_spread<=.25 and common_spread is not None
            and common_spread<=.25)
        trial[l]=dict(scales=by,across=scale_spread,common_across=common_spread,
            common_length=ds*int(overlap.sum()) if count else 0.,
            dem_width=dem_width[l],pass_screen=bool(ok))
    return trial


def site(code,line,other,sample,origin,table,survey,prior,nominal):
    start=survey.get(str(code),{}).get("start_m",0.)
    ref=table["levels"]["1.0"]["mean"]
    width=ref["width"]
    width_ob={str(l):[] for l in LEVELS}
    # Independent width checks from sections. One hundred metre
    # spacing here limits over-sampling long western routes.
    for point in np.arange(max(start,100.),line.length-99.,100.):
        for level,sec in axis.transect(line,point,sample,other).items():
            if isinstance(sec,dict):width_ob[level].append(sec["width"])
    widths={k:dict(count=len(y),median=np.median(y) if y else None) for k,y in width_ob.items()}
    regular=np.arange(start+2.5,line.length,5.)
    details={}
    overview={}
    for fixed in (False,True):
        key="fixed" if fixed else "scaled"
        records=[]
        fields=[]
        for scale in SCALES:
            for shift in ORIGINS:
                row,data=trial(line,other,sample,origin,width,start,scale,shift,fixed,regular)
                records.append(row)
                fields.append(data)
                if str(code) in prior and scale==1. and shift==0:
                    np.testing.assert_allclose(row["unfiltered"],prior[str(code)]["loss"],rtol=1.e-8,atol=1.e-10)
        details[key]=records
        overview[key]=digest(records,fields,5.,widths)
    for mode,item in overview.items():
        for lev,k in item.items():
            for z in k["scales"]:
                if z.get("missing"):continue
                # Convert the covered contribution only. Gaps
                # cannot supply a fitted or extrapolated loss.
                radius=ref["area"]/ref["perimeter"]
                z["equivalent_n"]=np.sqrt(table["manning"]**2+
                    z["curvature"]*radius**(4/3)/(2*G*table["length_m"]))
    passed=all(a["1.0"]["pass_screen"] for a in overview.values())
    info=dict(channel=code,section_sha=table["rows_sha256"],axis=line.length,start=start,
              nominal_width=nominal,width=width,baseline_n=table["manning"],length=table["length_m"],
              smoothing=overview,passed=passed,under_3_cells=bool(width<60))
    return info,details


def main():
    assert sha(ROOT/"extract.zip")==EXTRACT and sha(ROOT/"dem.zip")==DEM
    import resource
    def checkpoint(stage):
        print("Memory",stage,resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,flush=True)
    checkpoint("sources")
    all_sections=sections()
    checkpoint("tables")
    survey=json.loads((HERE/"marsh-sections.json").read_bytes())
    prior=json.loads((HERE/"pressure-coefficients.json").read_bytes())
    axes=channels()
    checkpoint("projected")
    import rasterio
    checkpoint("rasterio")
    summaries={}
    detail={}
    with rasterio.Env(GDAL_CACHEMAX=12000000,GDAL_NUM_THREADS="1"):
        with rasterio.open("zip://"+str(ROOT/"dem.zip")+"!dem_delta_10m_20250312.tif") as dem:
            assert dem.crs.to_epsg()==26910
            for code in REACHES:
                source,line=axes[code]
                sample,origin=relief(dem,line)
                other=sh.union_all([l for j,(_,l) in axes.items() if j!=code and line.distance(l)<2000.])
                result,all_trials=site(code,line,other,sample,origin,all_sections[str(code)],survey,
                                       prior,source["width_m"])
                summaries[str(code)]=result
                detail[str(code)]=all_trials
                print(code,round(result["width"],1),result["passed"],flush=True)
                del sample
                checkpoint(code)
    save("bend-scale-summary.json",dict(dem=DEM,extract=EXTRACT,reaches=summaries))
    save("bend-scale-segments.json",detail)


if __name__=="__main__":main()
