"""Map monitoring support without inspecting model fit or a conductivity observation."""
from html import unescape
from io import BytesIO
from math import pi
import json
import re

import numpy as np
from pypdf import PdfReader
from pyproj import Transformer
import shapely as sh

from tp_map_sources import WORK,LOCATION,NWS
from tp_map_image import BOX,SITE
from axis_profile import PROJ,records,shapes,draw
from axis_dwr import FILE,LINK
from marsh import HERE,save,sha

EARLY=(-121.351083,37.767389)
CAMERA=(508,419)
DARK_END=(353,403)
SOUTH=(547,506)
NORTH=(486,399)
CENTER_PIXELS=((1295,906),(1200,890),(1070,880),(899,901),(730,957),
               (608,943),(523,856),(501,743),(555,665),(665,532),(688,465),(606,435),
               (482,430),(348,388))


def html(p):
    x=p.read_text(errors="ignore")
    return " ".join(unescape(re.sub("<[^>]+>"," ",x)).split())


def check():
    original=json.loads((HERE/"tp-map-sources.json").read_bytes())
    for label,v in original.items():assert sha(WORK/(label+".bin"))==v["sha256"]
    station=html(WORK/"station.bin")
    thermal=html(WORK/"stations.bin")
    assert "TPPC1 TOM PAINE SLOUGH NEAR PESCADERO 37.7672 -121.35" in thermal
    assert "Station ID TPP" in station and "Latitude 37.767284° Longitude -121.351028°" in station
    assert "100 ( event ) ( EL COND ) SATELLITE 01/13/2022" in station
    assert "Latitude and longitude updated" in station and "07/23/2014" in station
    def pdf(k,n):
        reader=PdfReader(BytesIO((WORK/(k+".bin")).read_bytes()))
        return " ".join(reader.pages[n-1].extract_text().split())
    assert "Pescadero TPP Tom Paine Slough YSI EXO Sonde 1/13/2022" in pdf("document",2)
    assert "37.767284 -121.351028 B95425" in pdf("document",2)
    assert "Pescadero P.P. #6 TPP B95425 37.767389 -121.351083" in pdf("survey",12)
    assert "TPP Site affixed to pump platform on north bank" in pdf("survey",57)
    assert "accuracy of ±0.5 percent of reading" in pdf("survey",38)
    return dict(sensor=100,duration="E",parameter="specific conductance",units="µS/cm",
          documented_start="2022-01-13",platform="north bank pump platform",code="B95425",
          operator="DWR",source_document_pages={"survey":[12,35,38,53,57],"document":[2]},
          note="Plan reports ±0.5% for the EXO sensor. Actual field uncertainty and exact depth unknown.")


def pixel(uv,box,size):
    x,y=uv
    return sh.Point(box[0]+x*(box[2]-box[0])/size[0],box[3]-y*(box[3]-box[1])/size[1])


def sensor(p,reach,L):
    along=sh.line_locate_point(reach,p)
    d=along*L/reach.length
    centre=L/14.
    return dict(cross=sh.distance(p,reach),along=along,hydraulic=d,first=d<L/7.,
           weight=max(0.,1.-d/centre),point=sh.get_coordinates(sh.line_interpolate_point(reach,along))[0].tolist())


def transfer(p,reach,L,others):
    result=sensor(p,reach,L)
    result["near_other"]=sorted([[sh.distance(p,v),k] for k,v in others.items()])[:4]
    for radius in (10,50):
        theta=np.arange(720)*2.*pi/720.
        q=sh.points(p.x+radius*np.cos(theta),p.y+radius*np.sin(theta))
        y=sh.line_locate_point(reach,q)*L/reach.length
        result["bracket_"+str(radius)]=[float(y.min()),float(y.max())]
    return result


def image_coords(p,bb,dx):
    return [(p.x-bb[0])/dx,(bb[3]-p.y)/dx]


def active(p,s):
    l=Transformer.from_crs(26910,32610,always_xy=True)
    x,y=l.transform(p.x,p.y)
    j,i=int((BOX[3]-y)/10),int((x-BOX[0])/10)
    assert 0<=i<160 and 0<=j<100
    values=[]
    raw=[]
    for k in ("green","nir"):
        rec=s["bands"][k]
        path=WORK/(k+".npy")
        assert sha(path)==rec["sha256"]
        options=rec["description"][0]
        v=np.load(path)[0,j,i]
        raw.append(v*options["scale"])
        values.append(v*options["scale"]+options["offset"])
    a,b=values
    safe=min(a,b)>0 and a+b>.01
    # The catalog's scene-wide applied flag conflicts with the band offsets.
    # Report both and refrain from classifying wet pixels.
    g,n=raw
    return dict(cell=[i,j],scale_only=raw,offset_again=values,
          ndwi=(g-n)/(g+n) if min(g,n)>0 and g+n>.01 else None,
          ndwi_offset_again=(a-b)/(a+b) if safe else None)


def evaluate():
    metadata=check()
    records0=records()
    s=shapes()
    r,forms=draw(185,records0,*s)
    assert r["reproduced"] and (r["up"],r["down"])==(151,152)
    L=records0[185][0]["end_m"]
    assert abs(L-1376.172)<.001
    observations={"station":LOCATION,"stage_table":EARLY,"telemetry":NWS}
    source={k:sh.Point(PROJ.transform(*v)) for k,v in observations.items()}
    p=source["station"]
    reach=forms["native"]
    others={k:sh.LineString(v.points) for k,v in s[0].items() if k!=185}
    photo=json.loads((HERE/"tp-map-photos.json").read_bytes())
    for k,ref in photo.items():assert sha(HERE/(k+".png"))==ref["sha256"]
    sat=json.loads((HERE/"tp-map-sentinel.json").read_bytes())
    catalog=WORK/"catalog.bin"
    assert sha(catalog)==sat["catalog"]
    item=next(t for t in json.loads(catalog.read_bytes())["features"] if t["id"]==sat["scene"])
    meta=item["properties"]
    assert meta["earthsearch:boa_offset_applied"] is True
    metadata.update(applied_boa=True,baseline=meta["s2:processing_baseline"])
    assert sha(HERE/"tp-map-sentinel.png")==sat["bands"]["visual"]["png"]
    ref=sh.line_interpolate_point(reach,177*.3048/L,normalized=True)
    marks={k:pixel(v,SITE,(1200,960)) for k,v in {
        "platform":CAMERA,"open_edge":DARK_END,"near_north":NORTH,"near_south":SOUTH}.items()}
    marks.update(old_177ft=ref)
    key={}
    for name,pt in {**source,**marks}.items():
        key[name]=dict(easting=pt.x,northing=pt.y,detail_px=image_coords(pt,SITE,.25),
            context_px=image_coords(pt,BOX,.8),station_distance=p.distance(pt),
            support=transfer(pt,reach,L,others),sentinel=active(pt,sat))
        print(name,round(p.distance(pt),1),key[name]["support"]["hydraulic"],
                   key[name]["support"]["cross"],key[name]["sentinel"]["ndwi"])
    roads=[pixel(v,BOX,(2000,1250)) for v in CENTER_PIXELS]
    cover=[dict(pixel=px,offset=pt.distance(reach),point=sensor(pt,reach,L),satellite=active(pt,sat))
           for px,pt in zip(CENTER_PIXELS,roads)]
    contact={k:sensor(p,v,L) for k,v in forms.items()}
    nodes={k:list(s[1][k].points[0]) for k in (151,152)}
    output=dict(metadata=metadata,source=LINK,archive=sha(FILE),axis=r,control_points=observations,
            alternatives=contact,coordinates=key,route_checks=cover,physical_length=reach.length,
            mapped_nodes=nodes,width_bracket_m=marks["near_north"].distance(marks["near_south"]),
            first_cell_length=L/7,first_cell_center=L/14,previous_distance_m=177*.3048,
            previous_node_weight=1.-177*.3048*14/L,physical=key["station"]["support"])
    print("reported",output["physical"],"marks",output["width_bracket_m"])
    save("tp-map-points.json",output)


if __name__=="__main__":evaluate()
