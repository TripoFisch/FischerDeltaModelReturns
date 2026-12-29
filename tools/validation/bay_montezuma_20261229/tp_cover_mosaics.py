"""Independent USDA imagery verification. Save only survey-axis statistics and provenance."""
from datetime import datetime,timezone
from hashlib import sha256
from pathlib import Path
from urllib.parse import urlencode
from unittest.mock import patch
import inspect,json,math,sys

import numpy as np
import shapely as sh

from axis_orthophotos import SERVICE
from tp_map_sources import WORK
from tp_cover_fetch import data,axes,ROOT
import tp_cover_scan as scanner
from tp_cover_native import routes
from node197_geometry import normalize
from marsh import HERE,save,sha

YEARS=("2020","2022")


def tiles():
    planned={}
    for k,r in axes().items():
        x,y,w,h=r.bounds
        for i in range(math.floor((x-10)/1000),math.ceil((w+10)/1000)):
            for m in range(math.floor((y-10)/1000),math.ceil((h+10)/1000)):
                cell=sh.box(i*1000,m*1000,(i+1)*1000,(m+1)*1000)
                if cell.distance(r)>10:continue
                planned.setdefault((i,m),[]).append(k)
    return planned


def get():
    blocks=tiles()
    inventory={}
    for year in YEARS:
        base=SERVICE.replace("NAIP_2022","NAIP_"+year)
        errors=0
        for (i,m),labels in blocks.items():
            if errors>=2:break
            box=(i*1000,m*1000,(i+1)*1000,(m+1)*1000)
            url=base+"/exportImage?"+urlencode(dict(bbox=",".join(map(str,box)),bboxSR=26910,
                   imageSR=26910,size="2000,2000",format="png",f="image"),safe=",")
            name=f"sr-{year}-{i}-{m}"
            b=data(name,url,inventory)
            ok=b.startswith(b"\x89PNG")
            if not ok:errors+=1
            print(name,len(b),ok,flush=True)
            inventory[name].update(image=ok,box=box,size=[2000,2000],routes=labels,
                                    credit="USDA NAIP via CDFW")
            save("tp-cover-mosaics.json",inventory)


def satellite():
    source=json.loads((HERE/"tp-map-sentinel.json").read_bytes())
    values={}
    for k,q in source["bands"].items():
        f=WORK/(k+".npy")
        assert sha(f)==q["sha256"] and q["crs"]=="EPSG:32610"
        values[k]=np.load(f).astype(float)
    r=routes()[185]
    d,points=scanner.center(r)
    left,_,_,top=source["bands"]["green"]["bounds"]
    x,y=points[:,3,:].T
    rows=np.floor((top-y)/10).astype(int)
    cols=np.floor((x-left)/10).astype(int)
    green,nir=values["green"][0],values["nir"][0]
    keep=(rows>=0)&(rows<green.shape[0])&(cols>=0)&(cols<green.shape[1])
    s=np.flatnonzero(keep)
    _,ix=np.unique(rows[s]*green.shape[1]+cols[s],return_index=True)
    ids=s[ix]
    thirds=np.floor(d[ids]*3/r.length).astype(int)
    records={}
    for i in range(3):
        k=ids[thirds==i]
        a,b=rows[k],cols[k]
        q,g,n=values["visual"][:,a,b]
        use=(green[a,b]>0)&(nir[a,b]>0)&(np.maximum.reduce([q,g,n])>=25)&(np.minimum.reduce([q,g,n])<=245)
        part=records[i]=dict(cells=len(k),valid=use.sum())
        if not use.any():continue
        turns=(2*g-q-n)/np.maximum(q+g+n,1.)
        part["green"]=((turns>.1)&(g>n)&(g>q))[use].mean()
        for offset in (0.,-.1):
            y1=green[a,b][use]*.0001+offset
            y2=nir[a,b][use]*.0001+offset
            good=(y1>=0)&(y2>=0)&(y1+y2>0)
            z=(y1[good]-y2[good])/(y1[good]+y2[good])
            part[str(offset)]=dict(n=len(z),mean=z.mean() if len(z) else None,
                                    median=np.median(z) if len(z) else None)
    return dict(source=sha(HERE/"tp-map-sentinel.json"),scene=source["scene"],
            along=keep.sum(),possible=len(keep),unique=len(ids),thirds=records)


def evaluate():
    # Only the tile size, years, source CRS and output names change.
    code=inspect.getsource(scanner.sample)
    assert "600" in code and "300" in code
    env={}
    exec(compile(code.replace("600","2000").replace("300","1000"),"<mosaic-size>","exec"),
         vars(scanner),env)
    run=inspect.getsource(scanner.main)
    assert run.count('tp-cover-native.json')==2
    run=run.replace("tp-cover-native.json","tp-cover-mosaics.json").replace("tp-cover-checks.json","tp-cover-pattern.json")
    exec(compile(run,"<mosaic-contrast>","exec"),
         dict(vars(scanner),routes=axes,sample=env["sample"],DATES=YEARS),env)
    env["main"]()
    save("tp-cover-orbit.json",normalize(satellite()))


if __name__=="__main__":
    if sys.argv[1]=="fetch":get()
    else:evaluate()
