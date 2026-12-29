"""Independent geometric sensitivity variants, with fixed and unchanged resistance alternatives."""
from pathlib import Path
import json
import sys

import numpy as np

from tp_hydro_section import fields,geometry,convey
from tp_sounding_check import source
from marsh import HERE,save,sha
from node197_geometry import normalize

FT=.3048
LABELS=("bdirect","btrough","bwide","bfriction")
ELEV=2.
H=(1.,1.3,2.,2.2,3.,5.)


def distances(arm):
    data=source("tp-track-check.json")
    assert data["status"]["eligible"]
    def permit(t):
        if not t["both"]:return False
        if arm=="bdirect":return t["3.0"]["direct"]
        if arm=="btrough":return t["stress"]
        return True
    locations=[(t["at"],1.-t["2.0"]["minimum_margin"]) for t in data["links"] if permit(t)]
    assert len(locations)==dict(bdirect=1,btrough=4,bwide=13,bfriction=13)[arm]
    return locations


def lowered(part,factor):
    z,w,p=part
    assert min(z)<0 and max(z)>ELEV
    if factor==1:return part
    grid=np.sort(np.unique(np.r_[z,ELEV]))
    grid=grid[np.r_[True,np.diff(grid)>1.e-7]]
    widths=np.interp(grid,z,w)
    wetted=np.interp(grid,z,p)
    wet=np.maximum(wetted,widths)
    # Keep the upper increments. Only the lower part undergoes compression.
    low=grid<=ELEV
    p2=np.sqrt((1.-factor**2)*widths**2+factor**2*wet**2)
    adjustment=np.interp(ELEV,grid,p2)-np.interp(ELEV,grid,wetted)
    revised=(np.where(low,ELEV+(grid-ELEV)*factor,grid),widths,
                np.where(low,p2,wetted+adjustment))
    assert np.all(np.diff(revised[0])>1.e-7) and min(revised[2])>=0.
    area=np.asarray([fields(revised,t)[1] for t in revised[0]])
    assert (np.diff(area)>=0.).all()
    _,base,_=fields(part,ELEV)
    np.testing.assert_allclose(fields(revised,ELEV)[1]/base,factor,rtol=0.,atol=1.e-7)
    np.testing.assert_allclose([fields(revised,h)[0] for h in H if h>=ELEV],
                          [fields(part,h)[0] for h in H if h>=ELEV],rtol=0.,atol=1.e-6)
    return revised


def integrate(sections,d,L,n,h):
    heights=np.full(len(d),h) if np.isscalar(h) else np.asarray(h)
    y=np.asarray([convey(fields(s,e)) for s,e in zip(sections,heights,strict=True)])
    a=y[:,1]
    k=y[:,3]
    assert min(a)>0. and min(k)>0.
    weight=np.asarray([1 if i in (0,len(d)-1) else (4 if i%2 else 2) for i in range(len(d))])
    ds=L/(3.*(len(d)-1))
    return dict(volume_m3=ds*weight@a*FT**2,drag=(ds*weight@(1./k**2))*n**2,
                smallest_area_ft2=a.min(),smallest_perimeter_ft=y[:,2].min(),
                slowest_depth_ft=min(f-g[0][0] for f,g in zip(heights,sections,strict=True)),
                minimum_perimeter_minus_width_ft=min(y[:,2]-y[:,0]))


def shapes(archive,arm):
    sec,d=archive
    points=source("tp-hydro-shapes.json")["packages"]["aug19"]["channels"]["185"]
    n=points["n"]
    L=points["length_ft"]*FT
    np.testing.assert_allclose(d,np.linspace(0.,1.,19),rtol=0,atol=1.e-9)
    selected=distances(arm)
    rates=[]
    applied=[]
    for p in d:
        s,r=min(selected,key=lambda t:abs(t[0]-p))
        if abs(s-p)>1./(len(d)-1):
            s,r=None,1.
        rates.append(r)
        applied.append(s)
    assert rates[0]==1. and min(rates)>0 and max(rates)==1.
    revised=[lowered(q,r) for q,r in zip(sec,rates,strict=True)]
    old=integrate(sec,d,L,n,ELEV)["drag"]
    proposed=integrate(revised,d,L,n,ELEV)["drag"]
    rough=n
    if arm=="bfriction":
        rough=n*np.sqrt(old/proposed)
        assert .01<=rough<=n
    metrics={}
    for h in H:
        a=integrate(sec,d,L,n,h)
        b=integrate(revised,d,L,rough,h)
        metrics[str(h)]=dict(reference=a,changed=b,drag_ratio=b["drag"]/a["drag"])
    if arm=="bfriction":assert abs(metrics["2.0"]["drag_ratio"]-1.)<1.e-10
    return revised,dict(arm=arm,length_m=L,roughness=rough,original_n=n,locations=applied,
                 ratios=rates,stages=metrics,points=d)


def main():
    part=geometry()[185]
    data={}
    for a in LABELS:
        _,checks=shapes(part,a)
        data[a]=checks
        print(a,round(checks["roughness"],4),sum(x is not None for x in checks["locations"]),
             [(h,round(x["drag_ratio"],2),round(x["changed"]["volume_m3"]))
                  for h,x in checks["stages"].items()])
    save("tp-storage-shapes.json",normalize(dict(basis=sha(HERE/"tp-track-check.json"),
         version=sha(Path(__file__)),designs=data)))


if __name__=="__main__":main()
