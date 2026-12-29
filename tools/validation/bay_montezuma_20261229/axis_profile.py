"""Compare DWR hydraulic axes, explicit junction links and simplified map vertices."""
from io import BytesIO
import json
from pathlib import Path
from zipfile import ZipFile

import numpy as np
import shapely as sh
import shapefile
from pyproj import CRS,Transformer

from axis_dwr import FILE,read
from bend_memory import LEVELS,REACHES,ROOT,HERE,DEM,EXTRACT,relief,save,sha,info,wet_sections
from fdmr_plugins.dsm2 import grid

BASIS=HERE/"bend-memory.json"
PROJ=Transformer.from_crs(4326,26910,always_xy=True)
FORMS=("published","attached","rounded","native","reduced")


def records():
    assert sha(ROOT/"extract.zip")==EXTRACT
    with ZipFile(ROOT/"extract.zip") as z:
        data=json.loads(z.read("geometry.json"))
    return {r["id"]:(r,y) for r,y in zip(data["elements"],data["lines"],strict=True)}


def shapes():
    f=read()
    tables={}
    for k in ("channels_centerlines","nodes"):
        assert CRS.from_wkt(f[k+".prj"].decode()).to_epsg()==26910
        reader=shapefile.Reader(shp=BytesIO(f[k+".shp"]),dbf=BytesIO(f[k+".dbf"]))
        entries={q.record.as_dict()["id"]:q.shape for q in reader.iterShapeRecords()}
        assert len(reader)==len(entries)
        tables[k]=entries
    return tables["channels_centerlines"],tables["nodes"]


def projected(line):
    return sh.LineString(list(zip(*PROJ.transform(*np.asarray(line).T))))


def draw(code,extract,axis,nodes):
    r,published=extract[code]
    up,down=r["up"],r["down"]
    try:
        raw=axis[code]
        a,b=nodes[up].points[0],nodes[down].points[0]
    except KeyError as e:
        return dict(channel=code,error="missing id",element=str(e)),{}
    if len(raw.parts)!=1:return dict(channel=code,error="disconnected",parts=len(raw.parts)),{}

    def ll(p):
        return tuple(round(v,5) for v in grid.utm_to_lonlat(p[0],p[1],10))
    rawxy=list(raw.points)
    initial=[ll(p) for p in rawxy]
    if len(initial)<2:return dict(channel=code,error="insufficient points"),{}
    u,v=ll(a),ll(b)
    match=grid.orient(initial,u,v)
    def d(x,y):return sum((i-j)**2 for i,j in zip(x,y))
    flip=d(initial[0],v)+d(initial[-1],u)<d(initial[0],u)+d(initial[-1],v)
    if flip:
        rawxy.reverse()
        initial.reverse()
    first=initial[0]!=u
    last=initial[-1]!=v
    assert match==([u] if first else [])+initial+([v] if last else [])
    c=grid.Channel(code,up,down,0.,match)
    thinned=grid.geometry("audit",[c],{up:u,down:v})["lines"][0]
    ok=published==thinned
    report=dict(channel=code,up=up,down=down,parts=len(raw.parts),
               gap_up=sh.distance(sh.Point(a),sh.Point(rawxy[0])),
               gap_down=sh.distance(sh.Point(b),sh.Point(rawxy[-1])),
               source_count=len(initial),reversed=flip,insert_up=first,insert_down=last,
               generated=len(thinned),archive_count=len(published),reproduced=ok,
               start=list(rawxy[0]),end=list(rawxy[-1]))
    if not ok:
        report["error"]="producer does not recover extract"
        return report,{}
    # Keep the original thinning selection, removing only its two
    # synthetic endpoint entries. Do not restore any deleted points.
    cut=thinned[int(first):len(thinned)-int(last)]
    parts=dict(published=projected(published),attached=projected(match),
               rounded=projected(initial),native=sh.LineString(rawxy))
    if len(cut)>=2:parts["reduced"]=projected(cut)
    else:report["reduced_error"]="no remaining segment"
    return report,parts


def metrics(code,report,parts,sample,origin,ref):
    d=report.copy()
    stage=ref["start"]
    w=ref["width"]
    point=parts["published"].interpolate(stage)
    d.update(width=w,up_offset_w=d["gap_up"]/w,down_offset_w=d["gap_down"]/w)
    results=d["forms"]={}
    for kind,line in parts.items():
        start=line.project(point) if stage else 0.
        error=line.interpolate(start).distance(point)
        p=results[kind]=dict(length=line.length,n=len(line.coords),mapped_start=start,offset=error,levels={})
        if stage and error>.5*w or line.length<=start+1.e-8:
            p.update(error="unsupported start")
            continue
        span=line.length-start
        for k in LEVELS:
            key=str(k)
            alt=ref["levels"][key]["dem_width"]
            r=info(line,wet_sections(line,start,sample,origin,k),w,alt)
            cov=r["length"]/span
            assert cov<=1+1.e-8
            if kind=="published":
                np.testing.assert_allclose(r["memory"]["1.0"],ref["levels"][key]["memory"]["1.0"],rtol=1.e-7,atol=1.e-7)
            p["levels"][key]=dict(wet=cov,length=r["length"],sections=r["sections"],
               turns=r["turns"],dominant=r["dominant"],vector=r["memory"]["1.0"][0],
               angle=r["memory"]["1.0"][2],tail=r["tail"],positive=r["positive"],negative=r["negative"])
    eligible=all(k in results and len(results[k]["levels"])==3 for k in FORMS)
    d.update(geometry_screen=ref["usable"],candidate=False)
    if eligible:
        score={}
        for field in ("vector","angle"):
            check=score[field]={}
            for level in LEVELS:
                key=str(level)
                cost={k:results[k]["levels"][key][field] for k in FORMS}
                full=cost["native"]
                delta={k:v-full for k,v in cost.items()}
                compare={k:abs(v)/full if full>1.e-8 else None for k,v in delta.items()}
                check[key]=dict(absolute=delta,relative=compare,
                   link=cost["attached"]-cost["rounded"],thinning=cost["published"]-cost["attached"],
                   simplified_links=cost["published"]-cost["reduced"],rounding=cost["rounded"]-full)
        d["comparison"]=score
        offset=max(d["up_offset_w"],d["down_offset_w"])
        water=all(a["wet"]>=.8 and a["tail"] is not None and a["tail"]<=.2
                  for k in FORMS for a in results[k]["levels"].values())
        robust=all(v is not None and v<.25 for test in score.values()
                        for state in test.values() for v in state["relative"].values())
        d.update(offset_check=offset<1.,water_check=water,robust=robust,
                 candidate=bool(ref["usable"] and water and robust and offset<1.))
    return d


def main():
    assert sha(ROOT/"dem.zip")==DEM
    prev=json.loads(BASIS.read_bytes())
    cen=shapes()
    extract=records()
    summary={}
    import rasterio
    with rasterio.Env(GDAL_CACHEMAX=12000000,GDAL_NUM_THREADS="1"):
        with rasterio.open("zip://"+str(ROOT/"dem.zip")+"!dem_delta_10m_20250312.tif") as dem:
            assert dem.crs.to_epsg()==26910
            for code in REACHES:
                label=str(code)
                report,parts=draw(code,extract,*cen)
                if parts:
                    sample,origin=relief(dem,sh.GeometryCollection(list(parts.values())))
                    result=metrics(code,report,parts,sample,origin,prev["reaches"][label])
                    del sample
                else:result=report
                summary[label]=result
                print(label,report.get("source_count"),report.get("error","ok"),result.get("candidate"),flush=True)
    save("axis-evidence.json",dict(dwr=sha(FILE),dem=DEM,extract=EXTRACT,
        producer=sha(Path(grid.__file__)),basis=sha(BASIS),crs=26910,axes=summary))


if __name__=="__main__":main()
