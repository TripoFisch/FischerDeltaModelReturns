"""Validate source clocks, observation support and measuring locations before comparison."""
from collections import Counter
import csv
from datetime import datetime
from itertools import groupby
import json

from fdmr_adapters.cdec import to_utc
import numpy as np
from pypdf import PdfReader
import shapely as sh

from axis_profile import records,shapes,PROJ,draw
from discovery_fetch import ROOT,CIVIL,CASES,SITES,HERE,sha,save
from discovery_photos import SITE,BOX
from marsh import clock
from tp_map_points import html
from tp_map_sources import WORK
from node197_geometry import normalize,xy


def place():
    images=json.loads((HERE/"discovery-site-images.json").read_bytes())
    source=json.loads((HERE/"discovery-gauge-sources.json").read_bytes())
    f=WORK/"indian.bin"
    assert sha(f)==source["indian"]["sha256"]
    article=" ".join(PdfReader(str(f)).pages[2].extract_text().split())
    assert "east and west channel entrances to Discovery Bay" in article
    extract=records()
    g=shapes()
    r=sh.LineString(xy("east"))
    nodes={k:sh.Point(g[1][k].points[0]) for k in (196,197,198)}
    lines={ch:draw(ch,extract,*g)[1]["native"] for ch in (237,238)}
    out={}
    for k in SITES:
        info=images[k]
        assert sha(HERE/info["file"])==info["sha"]
        station=WORK/(k+".bin")
        assert sha(station)==source[k]["sha256"]
        meta=html(station)
        assert "Station ID "+k in meta and "12/14/2004 to present" in meta
        assert "as of October 1, 2006" in meta and "RIVER STAGE , FEET 1 ( event )" in meta
        lon,lat=SITE[k]
        assert ("Latitude %.6f° Longitude %.6f°"%(lat,lon)) in meta
        p=sh.Point(PROJ.transform(lon,lat))
        x0,y0,x1,y1=BOX[k]
        out[k]=dict(lon=lon,lat=lat,utm=(p.x,p.y),sensor=1,frequency="E",
              pixel=((p.x-x0)*840/(x1-x0),(y1-p.y)*700/(y1-y0)),
              distance_node={n:p.distance(v) for n,v in nodes.items()},
              distance_axis={j:p.distance(v) for j,v in lines.items()},
              east_axis_m=p.distance(r),east_chainage=r.project(p))
        print(k,out[k])
    return out


def read(k,c,fmt,sources):
    p=ROOT/(c+"-"+k+"."+fmt)
    request=sources[p.name]
    assert sha(p)==request["sha256"] and tuple(request["utc"])==clock(c)
    a,b=clock(c)
    raw=[]
    ambiguous=0
    if fmt=="json":
        for r in json.loads(p.read_bytes()):
            assert (r["stationId"],r["durCode"],r["SENSOR_NUM"],r["units"])==(k,"E",1,"FEET")
            raw.append((to_utc(r["date"]),r["date"]==r["obsDate"],r["value"],r["dataFlag"]))
    else:
        with p.open() as stream:
            for r in csv.DictReader(stream):
                assert (r["STATION_ID"],r["DURATION"],r["SENSOR_NUMBER"],r["UNITS"])==(k,"E","1","FEET")
                date=datetime.strptime(r["DATE TIME"],"%Y%m%d %H%M").replace(tzinfo=CIVIL)
                if date.utcoffset()!=date.replace(fold=1).utcoffset():
                    # Fall-back 1 am has two possible UTC instants. Withhold both.
                    ambiguous+=1
                    continue
                raw.append((int(date.timestamp()),r["DATE TIME"]==r["OBS DATE"],r["VALUE"],r["DATA_FLAG"]))
    n=Counter(t for t,*_ in raw)
    why=Counter()
    clean={}
    for t,d,x,flag in raw:
        try:x=float(x)
        except (TypeError,ValueError):x=np.nan
        if t<=a or t>b:why["out_of_window"]+=1
        elif n[t]!=1:why["duplicate"]+=1
        elif not d:why["observation_time"]+=1
        elif (flag or "").strip():why["flag"]+=1
        elif not np.isfinite(x) or abs(x)>=20:why["bad"]+=1
        elif t%900:why["off_clock"]+=1
        else:clean[t]=x
    t=np.arange(a+900,b+1,900)
    y=np.array([clean.get(v,np.nan) for v in t])
    return t,y,dict(file=p.name,digest=sha(p),total=len(raw)+ambiguous,ambiguous=ambiguous,exclude=dict(why),clean=len(clean))


def check():
    locations=place()
    sources=json.loads((HERE/"discovery-gauge-requests.json").read_bytes())
    allrows={}
    for c in CASES:
        overall={}
        support={}
        for k in SITES:
            t,y,j=read(k,c,"json",sources)
            tc,x,v=read(k,c,"csv",sources)
            np.testing.assert_array_equal(t,tc)
            ok=np.isfinite(x+y)
            assert ok.sum()>400
            diff=abs(x[ok]-y[ok])
            assert diff.max()<.0001
            common=np.where(ok,y,np.nan)
            repeats=max([sum(1 for _ in values) for a,values in groupby(common) if np.isfinite(a)] or [0])
            # Keep even surprising fast changes. Flag long exact repeats
            # for independent examination instead of making an arbitrary fix.
            assert repeats<48
            leaps=abs(np.diff(common))
            gaps=max([sum(1 for _ in q) for a,q in groupby(ok) if not a] or [0])
            support[k]=dict(json=j,csv=v,n=ok.sum(),largest_gap=gaps,maximum_disagreement=diff.max(),
                longest_constant=repeats,unmatched=np.sum(np.isfinite(x)!=np.isfinite(y)),
                jumps_1ft=np.sum(leaps>1.),largest_jump=np.nanmax(leaps),min=np.nanmin(common),
                max=np.nanmax(common),mean=np.nanmean(common),std=np.nanstd(common))
            overall[k]=common
        path=ROOT/(c+"-checked.npz")
        np.savez(path,t=t,**overall)
        joint=np.isfinite(overall["DBI"]+overall["DBD"])
        allrows[c]=dict(site=support,simultaneous=joint.sum(),digest=sha(path))
        print(c,[(k,v["n"],v["longest_constant"],round(v["largest_jump"],2)) for k,v in support.items()])
    save("discovery-gauge-support.json",normalize(dict(sites=locations,sources=allrows,
          raw=sha(HERE/"discovery-gauge-requests.json"),clock="civil request / standard JSON / civil CSV labels")))


if __name__=="__main__":check()
