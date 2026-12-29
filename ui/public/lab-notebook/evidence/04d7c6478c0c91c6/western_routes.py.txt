"""Project the mapped channel segments into the independently requested regional image."""
import json

from pyproj import Transformer
import numpy as np
from flow_truth import channels
from western_air import URL
from marsh import HERE,save


def main():
    data=json.loads((HERE/"western-connectivity.json").read_bytes())
    assert URL==data["photo"]["url"]
    wm=Transformer.from_crs(4326,3857,always_xy=True)
    convert=Transformer.from_crs(26910,3857,always_xy=True)
    a,b=wm.transform(-122.130,38.115)
    c,d=wm.transform(-122.015,38.208)
    step=max((c-a)/1460,(d-b)/1500)
    def pixel(pt):
        u,v=convert.transform(*pt)
        return [round((u-(a+c)/2)/step+730),round(((b+d)/2-v)/step+750)]
    geom=channels()
    rows={}
    for ch in sorted({k for r in data["routes"] for k in r["channels"]}):
        s,line=geom[ch]
        x=np.linspace(0,line.length,max(2,round(line.length/330)+1))
        samples=[pixel(line.interpolate(t).coords[0]) for t in x]
        rows[ch]=dict(start=s["up"],end=s["down"],positions=samples,length_m=line.length)
        print(ch,s["up"],s["down"],samples)
    save("western-routes.json",dict(photo=data["photo"],channels=rows))


if __name__=="__main__":
    main()
