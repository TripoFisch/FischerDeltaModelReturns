"""Screen DWR bathymetric coverage only in registered Tom Paine windows."""
from urllib.parse import urlencode
from pathlib import Path
import sys
import json
import os

from tp_hydro_sources import collect,SURVEY,HERE,ROOT,sha,save


def positions():
    from axis_profile import draw,shapes,records,PROJ
    import shapely as sh
    g=shapes()
    r=records()
    points={}
    channels={}
    for j in range(185,195):
        spec,lines=draw(j,r,*g)
        assert lines and spec["reproduced"]
        center=lines["native"]
        info=r[j][0]
        channels[j]=dict(shape=info,axis=center.length,source=spec)
        for percent in ([0,20,50,80,100] if j==185 else [50]):
            p=center.interpolate(center.length*percent/100.)
            points[str(j)+"-"+str(percent)]=dict(channel=j,center_m=[p.x,p.y],
                fraction=percent/100.,position=center.project(p))
        if j==185:
            p=sh.Point(PROJ.transform(-121.351028,37.767284))
            points["platform"]=dict(channel=185,center_m=[p.x,p.y],position=center.project(p),
                                    fraction=center.project(p)/center.length)
    save("tp-bathy-sites.json",dict(crs=26910,points=points,channels=channels))
    for k,v in channels.items():print(k,round(v["axis"]),v["shape"]["manning"],v["shape"]["bottom_m"])


def query(layer,k,p,start=0,server="MapServer"):
    x,y=p["center_m"]
    envelope=",".join("%.4f"%v for v in (x-50,y-50,x+50,y+50))
    params=dict(f="json",where="1=1",geometry=envelope,inSR=26910,geometryType="esriGeometryEnvelope",
            spatialRel="esriSpatialRelIntersects",outFields="OBJECTID,X,Y,Z",returnGeometry="true",
            returnZ="true",outSR=26910,orderByFields="OBJECTID",resultOffset=start,resultRecordCount=2000)
    return SURVEY.replace("FeatureServer",server)+"/"+str(layer)+"/query?"+urlencode(params)


def retrieve(tag):
    points=json.loads((HERE/"tp-bathy-sites.json").read_bytes())["points"]
    codes={"small":["platform"],"more":[s for s in points if s!="platform"]}
    urls={}
    for k in codes[tag]:
        p=points[k]
        for layer in ((57,29,25) if p["channel"]==185 else (57,29)):
            stem="point-"+str(layer)+"-"+k
            urls[stem+".json"]=query(layer,k,p)
    collect("tp-bathy-"+tag+".json",urls)


def pages():
    points=json.loads((HERE/"tp-bathy-sites.json").read_bytes())["points"]
    for n in range(1,5):
        earlier=("" if n==1 else "-more"+str(n-1))
        pages={}
        for k in ("192-50","193-50","194-50"):
            prefix="point-57-"+k
            last=json.loads((ROOT/(prefix+earlier+".json")).read_bytes())
            if last.get("exceededTransferLimit"):
                assert len(last["features"])==2000
                pages[prefix+"-more"+str(n)+".json"]=query(57,k,points[k],n*2000)
        if not pages:break
        collect("tp-bathy-pages"+str(n)+".json",pages)
        if len(pages)<3:break
    extra={str(n)+"-fields.json":query(n,"platform",points["platform"]).replace(
             "OBJECTID%2CX%2CY%2CZ","*").replace("resultRecordCount=2000","resultRecordCount=1")
             for n in (29,57)}
    extra["datum.html"]="https://cdec.water.ca.gov/misc/datum_change2006.html"
    collect("tp-bathy-fields.json",extra)


if __name__=="__main__":
    if sys.argv[1]=="axes":positions()
    elif sys.argv[1]=="pages":pages()
    else:retrieve(sys.argv[1])
