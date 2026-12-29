"""Audit all samples on matched 5 m physical transects without publishing drone imagery."""
from itertools import combinations
from io import BytesIO as BytesIO
import json

import numpy as np
from PIL import Image
import shapely as sh

from tp_cover_fetch import ROOT,DATES
from tp_cover_native import routes
from marsh import save,HERE,sha
from node197_geometry import normalize


def center(line):
    d=np.arange(2.5,line.length,5.)
    offsets=np.arange(-6,7,2)
    def vector(scale):
        return sh.get_coordinates(sh.line_interpolate_point(line,np.clip(d+scale,0,line.length)))
    c=vector(0)
    v=vector(5)-vector(-5)
    v/=np.linalg.norm(v,axis=1)[:,None]
    w=np.column_stack([-v[:,1],v[:,0]])
    return d,c[:,None,:]+w[:,None,:]*offsets[None,:,None]


def image(key,item):
    f=ROOT/(key+".bin")
    assert item["sha256"]==sha(f)
    p=Image.open(f)
    assert list(p.size)==item["size"]
    return np.asarray(p.convert("RGBA"))


def sample(index,j,line,record):
    d,xy=center(line)
    rgb=np.full((*xy.shape[:2],4),0,np.uint8)
    used=np.zeros(rgb.shape[:2],int)
    for k,x in record.items():
        if not k.startswith("sr-"+index+"-") or not x.get("image") or j not in x["routes"]:continue
        grid=image(k,x)
        west,south,east,north=x["box"]
        assert grid.shape[:2]==(600,600) and east-west==north-south==300
        row=np.floor((north-xy[:,:,1])*2).astype(int)
        col=np.floor((xy[:,:,0]-west)*2).astype(int)
        inside=(row>=0)&(row<600)&(col>=0)&(col<600)
        rgb[inside]=grid[row[inside],col[inside]]
        used+=inside
    assert used.max()<=1
    r,g,b,a=rgb.astype(float).transpose(2,0,1)
    raw=(a>0)
    shadow=(np.maximum.reduce([r,g,b])<25)
    white=(np.minimum.reduce([r,g,b])>245)
    valid=raw&~shadow&~white
    exg=(2*g-r-b)/np.maximum(1.,r+g+b)
    def portion(m,k,show):
        take=m&show
        shape=dict(n=m.sum(),valid=take.sum(),rate=take.sum()/max(1,m.sum()))
        if take.any():
            z=(g[:,k]>r[:,k])&(g[:,k]>b[:,k])
            shape["fraction"]={str(h):(z[take]&(exg[take,k]>h)).mean() for h in (.05,.1,.15)}
        return shape
    records={}
    for k in range(7):
        name=str(2*k-6)
        all_rows=np.ones(len(d),bool)
        row=records[name]=dict(primary=portion(all_rows,k,valid[:,k]),
                           retain_shadow=portion(all_rows,k,raw[:,k]&~white[:,k]),
                           outside=np.sum(~raw[:,k]),shadow=np.sum(raw[:,k]&shadow[:,k]))
        if j==185:
            thirds=np.minimum(2,(3*d/line.length).astype(int))
            row["blocks"]={str(i):portion(thirds==i,k,valid[:,k]) for i in range(3)}
    return records


def main():
    record=json.loads((HERE/"tp-cover-native.json").read_bytes())
    cells=routes()
    values={d:{j:sample(d,j,v,record) for j,v in cells.items()} for d in DATES}
    pairs=[]
    for a,b in combinations(cells,2):
        stock={}
        for offset in ("0","-2","2"):
            for d in DATES:
                for mode in ("primary","retain_shadow"):
                    u,v=(values[d][k][offset][mode] for k in (a,b))
                    if min(u["rate"],v["rate"])<.8:continue
                    for h in (".05",".1",".15"):
                        stock[(offset,d,mode,h)]=u["fraction"]["0"+h]-v["fraction"]["0"+h]
        def robust(tag):
            rows=[z for k,z in stock.items() if k[2]==tag]
            if len(rows)!=18:return {}
            axis=[z for k,z in stock.items() if k[0]=="0" and k[2]==tag]
            return dict(central=[min(axis),max(axis)],all=[min(rows),max(rows)],
                     passes=(min(axis)>=.20 and min(rows)>0) or (max(axis)<=-.20 and max(rows)<0))
        primary=robust("primary")
        dark=robust("retain_shadow")
        if primary or dark:
            pairs.append(dict(first=a,second=b,primary=primary,retain_shadow=dark,
                         transfers=primary.get("passes",False) and dark.get("passes",False)))
    save("tp-cover-checks.json",normalize(dict(years=values,contrasts=pairs,
               sources=sha(HERE/"tp-cover-native.json"))))
    print("valid transfer contrasts",sum(x["transfers"] for x in pairs),flush=True)


if __name__=="__main__":main()
