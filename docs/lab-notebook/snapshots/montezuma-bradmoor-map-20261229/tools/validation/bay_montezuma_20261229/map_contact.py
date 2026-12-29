"""Crossings with a continuous water path from the slough through two inner rings.

CDFW VegCAMP ds3221, CC BY 4.0. Derived 1 m raster and estimated crossing
centers. One-pixel contact alone does not imply a deep connection.
"""
from map_survey import DATA, MC, HERE, parts, source, load_footprint, save
from PIL import Image, ImageDraw
import numpy as np
from pyproj import Transformer
from scipy.ndimage import label, find_objects, binary_dilation, binary_erosion
from functools import partial


def raster(bounds,features):
    x0,y0,x1,y1=bounds
    dst=Image.new("L",(int(x1-x0)+1,int(y1-y0)+1),0)
    draw=ImageDraw.Draw(dst)
    def coords(line):
        return [(x-x0,y1-y) for x,y in line.coords]
    for f in features:
        for region in parts(f):
            if region.area==0:continue
            draw.polygon(coords(region.exterior),fill=1)
            for hole in region.interiors:
                draw.polygon(coords(hole),fill=0)
    return np.array(dst,dtype=bool)


def connectors(bounds,g,rim,xy):
    x0,y0,x1,y1=bounds
    result=[]
    paint=partial(raster,bounds)
    inside=paint([rim.buffer(-20)])
    deep=paint([rim.buffer(-40)])
    # Two independently simplified polygon edges can be separated by 2 m.
    margin=binary_dilation(paint([g["slough"]]),iterations=3)
    for k,units in (("water",["open"]),("ditches",["open","ditch"]),("mud",["open","ditch","mud"])):
        area=paint([g[a] for a in units if a in g])
        for shrink in (1,3,5):
            water=binary_erosion(area,iterations=shrink)
            holes,n=label(water,output=np.uint16)
            counts=np.bincount(holes[inside],minlength=n+1)
            both=np.bincount(holes[deep],minlength=n+1)
            # Use four-neighbour connectivity. Restrict contact to water
            # continuously entering the island, then return to its bank.
            mask=counts>0
            mask[0]=False
            contacts=margin & area & binary_dilation(mask[holes],iterations=shrink)
            del holes
            groups,n=label(binary_dilation(contacts,iterations=3),output=np.uint16)
            pieces=[]
            usable=[]
            for idx,region in enumerate(find_objects(groups),start=1):
                ii,jj=np.where(contacts[region]&(groups[region]==idx))
                ii+=region[0].start
                jj+=region[1].start
                if len(ii)==0: continue
                i,j=ii.mean()+.5,jj.mean()+.5
                size=np.hypot(np.ptp(ii),np.ptp(jj))
                x,y=x0+j,y1-i
                lon,lat=xy.transform(x,y)
                pieces.append(dict(group=k,erosion_m=shrink,span_m=size,lon=lon,lat=lat,x=x,y=y))
                usable.append((ii,jj))
            del groups
            mask=both>0
            mask[0]=False
            holes,n=label(water,output=np.uint16)
            connected=binary_dilation(mask[holes],iterations=shrink)
            del holes
            for row,(ii,jj) in zip(pieces,usable,strict=True):
                row["inner_40m"]=bool(connected[ii,jj].any())
            result.extend(pieces)
            print(k,shrink,[(round((p["x"]-x0)/3),round((y1-p["y"])/3),round(p["span_m"]),int(p["inner_40m"])) for p in pieces if p["span_m"]>=5])
    return result


if __name__=="__main__":
    rim,at,utm=load_footprint()
    xy=Transformer.from_crs(26910,4326,always_xy=True)
    receipt,g=source(rim)
    save("map-contacts.json",connectors(rim.buffer(200).bounds,g,rim,xy))
