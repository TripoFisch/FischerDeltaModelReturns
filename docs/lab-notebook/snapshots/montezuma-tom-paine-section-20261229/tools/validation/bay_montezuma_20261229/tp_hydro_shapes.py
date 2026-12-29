"""Original cross sections and the 3-gauge geometry. Keep raw and reported elevations separate."""
from hashlib import sha256
import json
import re
import h5py
import numpy as np
import shapely as sh

from axis_profile import draw,shapes,records,PROJ
from marsh import HERE,package,sha,save
from tp_hydro_sources import ROOT
from tp_map_points import html
from chadbourne_section import fields


def gauge_sites():
    datum=html(ROOT/"datum.html")
    assert "B95425 Y Tom Paine at P.P. #6 TPP ***" in datum
    assert "Station re-established and set to NAVD 88 datum" in datum
    assert "B95421 Y Tom Paine above Intake TPI -0.48" in datum
    assert "Tom Paine Slough above Mouth TPS -0.48" in datum
    top=records()
    g=shapes()
    lines={j:draw(j,top,*g)[1]["native"] for j in range(185,195)}
    rows={}
    for k in ("TPP","TPI","TPS"):
        text=html(ROOT/(k+".html"))
        assert "Station ID "+k in text and "RIVER STAGE , FEET 1 ( event )" in text
        assert "as of October 1, 2006" in text
        a,b=map(float,re.search(r"Latitude ([.\d]+)° Longitude ([-.\d]+)°",text).groups())
        p=sh.Point(PROJ.transform(b,a))
        layers={j:dict(chainage_m=r.project(p),axis_m=p.distance(r)) for j,r in lines.items()}
        codes={j:p.distance(sh.Point(g[1][j].points[0])) for j in (149,151,152,160)}
        rows[k]=dict(lat=a,lon=b,area_id=k,axes=layers,nodes=codes,unit="feet NAVD88")
        print(k,a,b,*[(n,round(d,2)) for n,d in codes.items()])
    return rows


def sections(c):
    filename=package(c)/("run" if c=="aug19" else "20261119T1200Z-asof")/"output/hist_fc_mss.h5"
    with h5py.File(filename,"r") as d:
        channels=d["hydro/input/channel"][:]
        index={k:list(channels["chan_no"]).index(k)+1 for k in range(185,195)}
        g=d["hydro/geometry"]
        h=g["virtual_xsect"]
        x=g["hydro_comp_point"][:]
        all_rows=[]
        for i in range(0,len(h),2400):
            subset=h[i:i+2400]
            all_rows.append(subset[np.isin(subset["chan_no"],list(index.values()))])
        samples=np.concatenate(all_rows)
        results={}
        for k,j in index.items():
            _,length,n,diff,a,b,_=channels[j-1]
            cp=np.sort(x["distance"][x["channel"]==j])
            points=samples[samples["chan_no"]==j]
            sig=sha256(b"".join(points[t].tobytes() for t in points.dtype.names)).hexdigest()
            parts=[]
            for i in sorted(set(points["vsecno"])):
                r=points[points["vsecno"]==i]
                z=r["elevation"]
                keep=np.r_[True,np.diff(z)>1.e-6]
                assert np.all(np.diff(z[keep])>1.e-6)
                sec=[z[keep],np.maximum(0.,r["width"][keep]),np.maximum(0.,r["wet_p"][keep])]
                probes={str(level):fields(sec,level).tolist() for level in (-.5,0.,1.,1.3,2.,2.2,3.,5.)}
                parts.append(dict(bottom_ft=z[0],count=len(z),values=probes))
            results[k]=dict(up=a,down=b,length_ft=length,n=n,dispersion_ft2_s=diff,
                             points_ft=cp.tolist(),sha=sig,sections=parts)
            if c=="aug19":
                print(k,round(n,4),len(cp),len(parts),[round(p["bottom_ft"],2) for p in parts],
                      [round(p["values"]["2.0"][1],2) for p in parts])
    return dict(release=package(c).name,digest=sha(filename),channels=results)


def main():
    out={c:sections(c) for c in ("aug19","nov19")}
    same=[j for j,d in out["aug19"]["channels"].items() if d==out["nov19"]["channels"][j]]
    save("tp-hydro-shapes.json",dict(packages=out,same=same,station=gauge_sites(),
          level="ft NAVD88",values=["width_ft","area_sqft","perimeter_ft"]))
    print("Identical",same)


if __name__=="__main__":main()
