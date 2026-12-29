"""Compare historical observations and node coordinates for Upper Jones."""
from pathlib import Path
from hashlib import sha256
from statistics import median
from collections import defaultdict
from math import hypot,cos,radians
from zipfile import ZipFile
import json
import csv
import os

def eat(p):
    return sha256(p.read_bytes()).hexdigest()


def distance(a,b):
    return hypot((a[0]-b[0])*111320*cos(radians((a[1]+b[1])/2)),(a[1]-b[1])*111132)


def main():
    land=Path(os.environ["VAL"])/"land_drains"
    zipfile=Path(os.environ["RESEARCH"])/"input/extract.zip"
    with ZipFile(zipfile) as f:
        geo=json.loads(f.read("geometry.json"))
    outlets={}
    for e,line in zip(geo["elements"],geo["lines"],strict=True):
        for label,end in [("up",0),("down",-1)]:
            if e[label] in (115,121):
                v=outlets.setdefault(e[label],dict(point=line[end],channels=[]))
                v["channels"].append(e["id"])
                assert distance(v["point"],line[end])<5
    metadata=json.loads((land/"stations.json").read_bytes())["stations"]
    names={k:s for k,s in metadata.items() if s["subarea"]==60}
    with (land/"measured.csv").open() as f:
        rows=[z for z in csv.DictReader(f) if z["station_number"] in names]
    paired=defaultdict(dict)
    pairs=defaultdict(dict)
    pump={}
    for number,s in names.items():
        p=[s["lon"],s["lat"]]
        d={n:round(distance(p,x["point"]),1) for n,x in outlets.items()}
        sample=defaultdict(list)
        year=defaultdict(list)
        counts=defaultdict(int)
        for r in rows:
            if r["station_number"]!=number:continue
            t=r["date"][:10]
            counts["pre2004" if t<"2004" else "prebreach" if t<"2004-06-03" else
                   "event" if t<"2005" else "following"]+=1
            if t<"2004":
                sample[t].append(float(r["ec_us_cm"]))
                year[t[:4]].append(float(r["ec_us_cm"]))
        for t,w in sample.items():paired[t][number]=median(w)
        for t,w in year.items():pairs[t][number]=median(w)
        vals=[median(q) for q in sample.values()]
        pump[number]=dict(name=s["name"],point=p,distance=d,counts=counts,
                days=len(vals),first=min(sample,default=None),last=max(sample,default=None),
                level=median(vals) if vals else None,range=[min(vals),max(vals)] if vals else None)
    codes=sorted(names,key=lambda k:names[k]["name"])
    result=dict(nodes=outlets,pump=pump,order=codes)
    for label,source in (("days",paired),("years",pairs)):
        x=[(v[codes[0]],v[codes[1]]) for v in source.values() if len(v)==2]
        result[label]=dict(n=len(x))
        if x:
            result[label].update(one=median(a for a,b in x),two=median(b for a,b in x),
               diff=median(a-b for a,b in x),ratio=median(a/b for a,b in x),
               firstHigher=sum(a>b for a,b in x))
    result["SHA256"]={k.name:eat(k) for k in (zipfile,land/"stations.json",land/"measured.csv")}
    Path("pumps.json").write_text(json.dumps(result,indent=2,allow_nan=False)+"\n")
    print(result)

if __name__=="__main__":main()
