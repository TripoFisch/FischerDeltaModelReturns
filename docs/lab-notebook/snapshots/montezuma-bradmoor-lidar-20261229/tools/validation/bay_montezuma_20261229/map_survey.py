"""Check Bradmoor against 2024 California VegCAMP polygon interpretation, ds3221.

Geometry in NAD83 UTM 10N. Projected coordinates, area summaries, clipped
polygons, representative channel points and the temporary review map are
derived from CDFW VegCAMP data, licensed under CC BY 4.0.
"""
import json
from collections import defaultdict
from zipfile import ZipFile

import numpy as np
import shapely as sh
from pyproj import Transformer
from bradmoor import load_footprint, IN, KX, KY, RIM, PORTS
from marsh import MC, HERE, sha, save
from fetch_vegetation import DATA, SOURCE


def kind(row):
    unit=row["MapClass"]
    if row["Habitat"]=="Sloughs":
        return "slough"
    if row["Habitat"]!="Tidal":
        return "leveed"
    if unit=="Open Water Mapping Unit":
        return "open"
    if unit=="Tidal Mudflat Mapping Unit":
        return "mud"
    if unit=="Ditch Mapping Unit":
        return "ditch"
    if row["CalVegType"]=="Annual Grasses and Forbs":
        return "grassland"
    if row["CalVegType"]=="Tule - Cattail":
        return "emergent"
    return "other"


def parts(p):
    if p.is_empty:
        return
    if p.geom_type.startswith("Multi") or p.geom_type=="GeometryCollection":
        for component in p.geoms:
            yield from parts(component)
    else:
        yield p


def source(rim):
    window=rim.buffer(180)
    files=json.loads((DATA/"receipt.json").read_bytes())
    groups=defaultdict(list)
    count=0
    total=0
    for k,v in files.items():
        assert sha(DATA/k)==v["sha256"]
        if k=="ids.json":
            continue
        for row in json.loads((DATA/k).read_bytes())["features"]:
            total+=1
            a=row["attributes"]
            assert a["Ortho_NAIP_Year"]==2024
            rings=row["geometry"]["rings"]
            bbox=sh.box(*sh.MultiLineString(rings).bounds)
            if not bbox.intersects(window):
                continue
            # Build even-odd rings, retaining both islands and holes.
            b=sh.build_area(sh.MultiLineString(rings))
            if not b.is_valid:
                b=b.buffer(0)
            polygon=b.intersection(window)
            if polygon.area>0:
                groups[kind(a)].append(polygon)
                count+=1
    return dict(files=files,objects=total,intersected=count),{k:sh.union_all(t) for k,t in groups.items()}


def active(grid,utm):
    dx=grid["dx"]
    x,y=np.meshgrid(np.arange(grid["nx"]+1),np.arange(grid["ny"]+1))
    m,n=utm.transform(grid["lon0"]+x*dx/KX,grid["lat0"]+y*dx/KY)
    bed=np.asarray(grid["bed"],float).reshape(y.shape[0]-1,x.shape[1]-1)
    def pt(y,x):
        return m[y,x],n[y,x]
    cells=[]
    for i,j in zip(*np.where(np.isfinite(bed)),strict=True):
        cells.append(sh.Polygon([pt(i,j),pt(i,j+1),pt(i+1,j+1),pt(i+1,j)]))
    assert len(cells)==393
    return sh.union_all(cells)


def stats(poly,groups):
    areas={k:p.intersection(poly).area for k,p in groups.items()}
    covered=sh.union_all(list(groups.values())).intersection(poly).area
    return dict(area_m2=poly.area,areas_m2=areas,covered=covered/poly.area,
                gap_m2=poly.area-covered,overlap_m2=sum(areas.values())-covered)


def crossings(rim,water,xy):
    d={}
    for buffer in (-40,-20,0,20,40,60):
        line=rim.buffer(buffer).exterior
        channels=[]
        for path in parts(sh.line_merge(line.intersection(water))):
            if path.length<3:
                continue
            p=path.interpolate(.5,normalized=True)
            lon,lat=xy.transform(p.x,p.y)
            channels.append(dict(length=path.length,x=p.x,y=p.y,lon=lon,lat=lat,
                                 station=rim.exterior.project(p)))
        d[str(buffer)]=sorted(channels,key=lambda row:row["station"])
    return d


def render(rim,block,groups,spots,out):
    from PIL import Image,ImageDraw
    px=3.
    x0,y0,x1,y1=rim.buffer(200).bounds
    img=Image.new("RGB",(int((x1-x0)/px)+1,int((y1-y0)/px)+1),"white")
    def conv(a):
        return [((x-x0)/px,(y1-y)/px) for x,y in a]
    colors=dict(grassland="#c7ae7c",leveed="#968978",emergent="#b1ce89",other="#759c73",
                slough="#13476e",open="#3398cd",ditch="#2ae6f7",mud="#efceca")
    for k,g in groups.items():
        mask=Image.new("L",img.size,0)
        draw=ImageDraw.Draw(mask)
        for part in parts(g):
            if part.area<=0:continue
            draw.polygon(conv(part.exterior.coords),fill=255)
            for h in part.interiors:
                draw.polygon(conv(h.coords),fill=0)
        img.paste(colors[k],mask=mask)
    draw=ImageDraw.Draw(img)
    for a in parts(block):
        draw.line(conv(a.exterior.coords),fill="white",width=2)
    draw.line(conv(rim.exterior.coords),fill="#db1010",width=1)
    for label,ps in spots.items():
        for p in ps:
            x,y=conv([(p["x"],p["y"])])[0]
            draw.ellipse((x-5,y-5,x+5,y+5),outline="#000000",fill="#ffff00" if label=="rim" else "#ff40ef")
    draw.rectangle((0,0,img.width,24),fill="white")
    draw.text((10,5),"Bradmoor 2024  |  CDFW VegCAMP ds3221, CC BY 4.0  |  Simplified polygons  |  3 m per pixel",fill="black")
    img.save(out)


def main():
    rim,at,utm=load_footprint()
    xy=Transformer.from_crs(26910,4326,always_xy=True)
    grid=json.loads((HERE/"bradmoor-grid.json").read_bytes())
    block=active(grid,utm)
    receipt,g=source(rim)
    report=dict(source="CDFW VegCAMP ds3221, CC BY 4.0. Projected and simplified for site analysis.",receipt=receipt,
                footprint=stats(rim,g),grid=stats(block,g),spots={},crossings={})
    print(report["footprint"],report["grid"],flush=True)
    for label,ports in PORTS.items():
        ps=report["spots"][label]=[]
        for (nd,side,pixel),p in zip(ports,grid["spots"][label],strict=True):
            assert nd==p["node"] and side==p["side"]
            x,y=utm.transform(*at(*pixel))
            point=sh.Point(x,y)
            ps.append(dict(node=nd,x=x,y=y,distances={k:v.distance(point) for k,v in g.items()}))
    for key,classes in (("slough",["slough"]),("water",["slough","open"]),("mud",["slough","open","mud","ditch"])):
        water=sh.union_all([g[k] for k in classes if k in g])
        rows=report["crossings"][key]=crossings(rim,water,xy)
        print(key,{k:[round(c["length"]) for c in r if c["length"]>15] for k,r in rows.items()})
    render(rim,block,g,report["spots"],MC/"island-map.png")
    save("map-survey.json",report)


if __name__=="__main__":
    main()
