"""Position five additional marsh instrument cards before fetching observations."""
from pathlib import Path
import csv
import json
import re
import h5py
import numpy as np
from pyproj import Transformer
from shapely.geometry import Point
from marsh import HERE, MC, CASES, TR, package, save
from flow_truth import TRANSFORM, channels

TABLE={"SNC":(-122.08315,38.18476),"CYG":(-122.09029,38.152668),"VOL":(-122.04901,38.18080),
       "GYS":(-122.09581,38.11918),"ROR":(-121.88750,38.09310)}
PICTURES={
  "SNC": "https://gis.wildlife.ca.gov/images/rest/services/Base_Remote_Sensing/NAIP_2022/ImageServer/exportImage?bbox=-122.090,38.179,-122.075,38.191&bboxSR=4326&imageSR=3857&size=540,465&format=jpg&f=image",
  "CYG": "https://gis.wildlife.ca.gov/images/rest/services/Base_Remote_Sensing/NAIP_2022/ImageServer/exportImage?bbox=-122.098,38.147,-122.082,38.160&bboxSR=4326&imageSR=3857&size=540,465&format=jpg&f=image",
  "GYS": "https://gis.wildlife.ca.gov/images/rest/services/Base_Remote_Sensing/NAIP_2022/ImageServer/exportImage?bbox=-122.101,38.113,-122.086,38.125&bboxSR=4326&imageSR=3857&size=540,465&format=jpg&f=image",
  "VOL": "https://gis.wildlife.ca.gov/images/rest/services/Base_Remote_Sensing/NAIP_2022/ImageServer/exportImage?bbox=-122.057,38.175,-122.039,38.187&bboxSR=4326&imageSR=3857&size=540,465&format=jpg&f=image",
  "ROR": "https://gis.wildlife.ca.gov/images/rest/services/Base_Remote_Sensing/NAIP_2022/ImageServer/exportImage?bbox=-121.893,38.089,-121.882,38.098&bboxSR=4326&imageSR=3857&size=540,465&format=jpg&f=image"
}


def project(loc,routes):
    p=Point(TRANSFORM(*loc))
    ll=Transformer.from_crs(26910,4326,always_xy=True)
    hits=[]
    for k in sorted(routes,key=lambda k:routes[k][1].distance(p))[:3]:
        row,line=routes[k]
        ratio=line.project(p,normalized=True)
        nearest=line.interpolate(ratio,normalized=True)
        dist=line.distance(p)
        hits.append(dict(channel=k,up=row["up"],down=row["down"],distance_m=dist,
                         foot=ll.transform(nearest.x,nearest.y),
                         start=ll.transform(*line.coords[0]),end=ll.transform(*line.coords[-1]),
                         fraction=ratio,model_m=ratio*row["end_m"],remaining_m=(1-ratio)*row["end_m"],
                         width=row["width_m"],supported=dist<row["width_m"]/2+50))
    return dict(location=loc,neighbors=hits)


def whole():
    cards=json.loads((MC/"supplement-cards.json").read_bytes())
    reference=HERE.parent/"bay_reaches_20261229/station-clocks.csv"
    with reference.open(newline="") as stream:
        rows=list(csv.DictReader(stream))
    for c in CASES:
        old=[r["site"] for r in rows if r["case"]==c]
        assert len(old)==43 and not set(old)&TABLE.keys()
        flags=json.loads((TR/(c+"-flags.json")).read_bytes())
        assert set(r["site"] for r in flags.values())==set(old)
    geo=channels()
    sites={}
    for k,loc in TABLE.items():
        card=cards[k]
        desc=next(v for v in card["sensors"] if v.startswith("Latitude"))
        lat,lon=map(float,re.findall(r"-?\d+\.\d+",desc))
        entry=sites[k]=dict(agency=project(loc,geo),card=project((lon,lat),geo),
                  offset_m=Point(TRANSFORM(*loc)).distance(Point(TRANSFORM(lon,lat))),
                  source=card,image=PICTURES[k],archive={})
        x,y=[entry[t]["neighbors"][0] for t in ("agency","card")]
        nearest=x["channel"]
        test=x["supported"] and y["supported"] and nearest==y["channel"]
        for c in ("aug19","nov19"):
            sub="run" if c!="nov19" else "20261119T1200Z-asof"
            with h5py.File(package(c)/sub/"output/hist_fc_mss.h5") as z:
                inp=z["hydro/input"]
                ch,=[r for r in inp["channel"][:] if r["chan_no"]==nearest]
                assert (ch["upnode"],ch["downnode"])==(x["up"],x["down"])
                assert abs(ch["length"]*.3048-x["model_m"]-x["remaining_m"])<.03
                gates=[r["name"].decode().strip() for r in inp["gate"][:] if r["from_identifier"].decode().strip()==str(nearest)]
                boundary=[r["name"].decode().strip() for name in ("boundary_stage","boundary_flow") for r in inp[name][:]
                          if r["node"] in (x["up"],x["down"])]
                markers=[r["name"].decode().strip() for r in inp["output_channel"][:] if r["chan_no"]==nearest]
                entry["archive"][c]=dict(gates=gates,at_boundary=boundary,channel_markers=markers)
                test=test and not boundary and not gates
        active=any("100 ( event )" in line and "present" in line for line in card["sensors"])
        entry.update(registered_43=False,eligible=test and active,card_active=active)
        print(k,entry["eligible"],round(entry["offset_m"],1),[(r["channel"],round(r["distance_m"],1),round(r["model_m"])) for r in (x,y)],x["width"],gates)
    save("west-gauge-map.json",sites)


if __name__=="__main__":
    whole()
