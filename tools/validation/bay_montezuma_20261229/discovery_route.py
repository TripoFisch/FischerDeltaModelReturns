"""Connected-water chainage and contributing areas, using public OSM shorelines."""
import json
from pathlib import Path
import subprocess

import numpy as np
from scipy.ndimage import distance_transform_edt
import shapely as sh

from discovery_lagoon_basins import read_inputs,read,ATTRIBUTION
from discovery_lagoon_sources import ROOT
from marsh import HERE,sha,save

EXE=ROOT/"route"
SRC=HERE/"discovery_route.rs"


def build():
    cmd=["rustc","--edition","2021","-O","-C","codegen-units=1",SRC.name]
    subprocess.run([*cmd,"--test","-o",ROOT/"route-test"],check=True)
    checked=subprocess.check_output([str(ROOT/"route-test"),"--test-threads=1"],text=True)
    assert "2 passed" in checked
    subprocess.run([*cmd,"-o",EXE],check=True)
    return dict(binary=sha(EXE),source=sha(SRC),command=cmd,tests=checked.splitlines(),
                version=subprocess.check_output(["rustc","--version"],text=True).strip())


def route(shape,targets,dx,b):
    lo,bot,hi,top=shape.bounds
    x=np.arange(np.floor(lo/dx)-2,np.ceil(hi/dx)+2)*dx+dx/2
    y=np.arange(np.floor(bot/dx)-2,np.ceil(top/dx)+2)*dx+dx/2
    sh.prepare(shape)
    wet=sh.contains_xy(shape,x[None,:],y[:,None])
    row,col=np.where(wet)
    start,end=targets
    def nearest(t):
        s=(x[col]-t[0])**2+(y[row]-t[1])**2
        k=int(s.argmin())
        return int(row[k])*len(x)+int(col[k]),float(np.sqrt(s[k]))
    i,p=nearest(start)
    j,q=nearest(end)
    del row,col
    radius=(distance_transform_edt(wet)*dx).astype("<f4")
    positions=subprocess.check_output([str(EXE),*map(str,(len(x),dx,b,i,j))],input=radius.tobytes())
    info=dict(dx=dx,b=b,n=int(wet.sum()),projection=[p,q],connected=positions!=b"disconnected\n")
    if not info["connected"]:return info
    z=np.fromstring(positions,sep=" ").reshape(-1,2)
    cost,n=z[0]
    assert n==len(z)-1
    nodes,counts=z[1:].astype(int).T
    r,c=np.divmod(nodes,len(x))
    xy=np.column_stack((x[c],y[r]))
    path=np.r_[0.,np.cumsum(np.linalg.norm(np.diff(xy,axis=0),axis=1))]
    edge=radius[r,c]
    sections=2.*edge
    mid=(path>.05*path[-1])&(path<.95*path[-1])
    fractions={name:float(counts[path<=path[-1]*cut].sum()/counts.sum())
               for name,cut in (("third",1/3),("half",.5),("two_thirds",2/3))}
    # The ray clearance is a lower-bound local opening scale in the
    # discretized map. It is not a surveyed channel width or depth.
    info.update(cost=cost,length=path[-1],assigned=int(counts.sum()),area_m2=int(counts.sum())*dx**2,
            whole_minimum_m=float(sections.min()),interior_diameter_m=np.percentile(sections[mid],[0,10,50,90]).tolist(),
            front_area_fraction=fractions,
            axis=sh.get_coordinates(sh.simplify(sh.LineString(xy),dx)).tolist())
    print(dx,b,"length",round(path[-1]),"projection",p,q,"fraction",fractions,"missing",int(wet.sum()-counts.sum()))
    return info


def main():
    receipts=build()
    _,_,shapes,sites=read_inputs()
    earlier=read("discovery-lagoon-basins.json")
    assert earlier["connected"]
    name=earlier["nearest"]["DBD"]
    assert name==earlier["nearest"]["west_inside"]
    targets=sites["west_inside"],sites["DBD"]
    runs={}
    for label,dx,b in (("main",4,1.),("direct",4,0.),("center",4,2.),("coarse",8,1.),("fine",2,1.)):
        runs[label]=route(shapes[name],targets,dx,b)
    main=runs["main"]
    valid=all(v["connected"] and max(v["projection"])<100.
             and (v["b"]==0 or abs(v["length"]/main["length"]-1.)<.10)
             for v in runs.values())
    save("discovery-route-map.json",dict(attribution=ATTRIBUTION,crs="EPSG:26910",arm=name,
               inputs=sha(HERE/"discovery-lagoon-basins.json"),receipt=receipts,
               endpoints=targets,guard=bool(valid),runs=runs))


if __name__=="__main__":main()
