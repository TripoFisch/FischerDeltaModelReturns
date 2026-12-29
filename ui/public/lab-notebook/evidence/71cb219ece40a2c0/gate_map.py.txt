"""Support checks for the two Montezuma gauges, independent of hydraulic skill."""
import json

import numpy as np
from pyproj import Transformer
import rasterio
from shapely.geometry import Point
from shapely.ops import unary_union

from flow_truth import ROOT, TRANSFORM, channels
from west_geometry import DEM_SHA, EXTRACT_SHA, digest, terrain
from marsh import HERE, save

DETAIL = "https://gis.wildlife.ca.gov/images/rest/services/Base_Remote_Sensing/NAIP_2022/ImageServer/exportImage?bbox=-121.893,38.089,-121.882,38.098&bboxSR=4326&imageSR=3857&size=820,850&format=jpg&f=image"
REACH = "https://gis.wildlife.ca.gov/images/rest/services/Base_Remote_Sensing/NAIP_2022/ImageServer/exportImage?bbox=-121.909,38.087,-121.866,38.134&bboxSR=4326&imageSR=3857&size=830,1152&format=jpg&f=image"


def pixel(x, y):
    """ArcGIS export pads the shorter dimension to preserve map scale."""
    xy = Transformer.from_crs(4326,3857,always_xy=True)
    utm = Transformer.from_crs(3857,26910,always_xy=True)
    l, b = xy.transform(-121.893,38.089)
    r, t = xy.transform(-121.882,38.098)
    scale = max((r-l)/820, (t-b)/850)
    return np.array(utm.transform((l+r)/2+(x-410)*scale,(b+t)/2+(425-y)*scale))


def transect(line, d, sample, other):
    start = np.asarray(line.interpolate(max(0,d-45)).coords[0])
    end = np.asarray(line.interpolate(min(d+45,line.length)).coords[0])
    v = (end-start) / np.linalg.norm(end-start)
    left = np.array([-v[1], v[0]])
    offset = np.arange(-300.,301.,5.)
    xy = np.asarray(line.interpolate(d).coords[0]) + np.outer(offset,left)
    bed = sample(xy)
    def why(j):
        if j<0 or j>=len(offset):
            return "edge"
        if not np.isfinite(bed[j]):
            return "unknown"
        if bed[j]>=1:
            return "land"
        if Point(xy[j]).distance(other) < Point(xy[j]).distance(line):
            return "other reach"
        return None
    lo = hi = len(offset)//2
    if why(lo):
        return {"failed":why(lo)}
    while not why(lo-1):
        lo -= 1
    while not why(hi+1):
        hi += 1
    depth = 1-bed[lo:hi+1]
    return dict(right_stop=why(lo-1),left_stop=why(hi+1), from_m=offset[lo], to_m=offset[hi],
                width_m=len(depth)*5, area_m2=np.sum(depth)*5, max_depth_m=depth.max())


def main():
    record = json.loads((HERE/"audit.json").read_bytes())
    axes = channels()
    a,b = pixel(449,483),pixel(550,409)
    v = (b-a)/np.linalg.norm(b-a)
    left = np.array([-v[1],v[0]])
    mid = (a+b)/2
    def position(p):
        pos = np.array(p.coords[0])
        normal = float((pos-mid)@left)
        return dict(to_nw_m=normal, along_from_sw_m=float((pos-a)@v), mid_distance_m=float(np.linalg.norm(pos-mid)),
                    side="northwest" if normal>10 else "southeast" if normal< -10 else "unresolved")
    out = dict(links=[DETAIL,REACH], inputs={"dem.zip":DEM_SHA,"extract.zip":EXTRACT_SHA},
               width_of_visible_line_m=float(np.linalg.norm(a-b)), axes={})
    assert digest(ROOT/"dem.zip")==DEM_SHA
    with rasterio.open("zip://"+str(ROOT/"dem.zip")+"!dem_delta_10m_20250312.tif") as dem:
        assert dem.crs.to_epsg()==26910
        for cid,site in ((512,"MSL"),(513,"NSL")):
            topo=record["packages"]["frozen-20261204"]["channels_ft"][str(cid)]
            s, line = axes[cid]
            assert (s["up"],s["down"])==(topo["upnode"],topo["downnode"])
            length = topo["length"]*.3048
            row = record["gauges"][site]
            p = (row["longitude"],row["latitude"])
            gauge = Point(TRANSFORM(*p))
            geom = line.project(gauge)
            _, ch, dist = record["cases"]["aug19"]["station_positions_m"][site]
            assert ch==cid
            old = dist / length * line.length
            sample=terrain(dem,line,175,[p])
            gate = line.length if cid==512 else 0.
            r = out["axes"][cid]=dict(physical_axis_m=line.length, modeled_m=length, site=site, gauge=position(gauge),
                  projection_m=geom, original_m=old, along_difference_m=geom-old, perpendicular_m=gauge.distance(line),
                  axis_gate=position(line.interpolate(gate)), original_at=position(line.interpolate(old)))
            # A nearby parallel slough must not be counted as main-channel water.
            others = unary_union([l for k,(_,l) in axes.items() if k!=cid and l.distance(line)<=450])
            sec = r["sections"]={}
            places=dict(observation=old, pin=geom)
            for ft in (100,300):
                places["gate_"+str(ft)+"ft"] = gate + (1 if cid==513 else -1)*ft*.3048
            if cid==512:
                places.update(original_velocity=5750*.3048/length*line.length, original_head=6038*.3048/length*line.length)
            for k,d in places.items():
                sec[k]=transect(line,d,sample,others)
            print(cid,{k:t for k,t in r.items() if k!="sections"})
    save("gate-map.json",out)


if __name__ == "__main__":
    main()
