"""Diagnose depth source and survey age for every section and quadrature."""
from contextlib import ExitStack
from hashlib import sha256
from pathlib import Path
import json
import sys

import numpy as np
from rasterio.warp import transform
from fdmr_runner.exchange import Mesh

from patch import quadrature
from profiles import SITES
from sections import DX,MSL,Survey
from tables import read_table


def load_tables(folder):
    receipts=json.loads((folder/"tables.json").read_bytes())
    tables={}
    for key,entry in receipts.items():
        file=folder/(key+".xml")
        assert sha256(file.read_bytes()).hexdigest()==entry["sha256"]
        tables[key]=read_table(file)
    return tables,receipts


def identify(atlas,x,y):
    tx,ty=np.array(transform("EPSG:4326","EPSG:26910",x.tolist(),y.tolist()))
    out=np.full((len(tx),3),np.nan)
    src=np.full(len(tx),"",dtype="U12")
    for code,tile in atlas.tiles.items():
        a,b,c,d=tile.bounds
        use=np.flatnonzero((tx>=a)&(tx<c)&(ty>b)&(ty<=d)&~np.isfinite(out[:,0]))
        if len(use):
            out[use]=np.array(list(tile.sample(zip(tx[use],ty[use]))))
            src[use]=code
    return out,src


def source(tables,src,contributors):
    return [tables[k].get(int(c),{}) if np.isfinite(c) else {}
            for k,c in zip(src,contributors)]


def quality(rows,weights):
    flag=np.array([int(r.get("bathy_coverage") or "-1") for r in rows])
    dates=sorted({d for r in rows if r.get("bathy_coverage")=="1" and (d:=r.get("survey_date_end"))})
    licenses=sorted({d for r in rows if (d:=r.get("license_name"))})
    return dict(measured=float(weights[flag==1].sum()),
                interpolated=float(weights[flag==0].sum()),
                unknown=float(weights[(flag!=0)&(flag!=1)].sum()),
                measured_date_range=dates[::max(1,len(dates)-1)],licenses=licenses)

def describe(m,folder,geo,trial,atlas,tables):
    report={}
    for site in SITES:
        station=json.loads((folder/(site+".json")).read_bytes())["stations"][0]
        element=trial[site]["bin"]
        nodes=element["nodes"]
        lonlat=np.c_[m.lon,m.lat][nodes]
        data,src=identify(atlas,*lonlat.T)
        vertices=[]
        for ix,row in enumerate(source(tables,src,data[:,2])):
            entries=dict(node=nodes[ix],weight=element["weights"][ix],
                         mesh_m=element["depth_m"][ix],
                         chart_m=MSL-data[ix,0] if np.isfinite(data[ix,0]) else None,
                         uncertainty_m=data[ix,1] if np.isfinite(data[ix,1]) else None,
                         bathy_coverage=row.get("bathy_coverage"),
                         source=row.get("source_survey_id"),date=row.get("survey_date_end"))
            vertices.append(entries)
        result=report[site]=dict(vertices=vertices,sections={},elements={})
        for scale,info in geo["sections"][site].items():
            start,last=info["offset_minmax_m"]
            offsets=np.arange(start,last+DX,DX)
            data,src=atlas.sample(station,info["sign"]*(info["centre_range_m"]+offsets))
            assert sha256((MSL-data[:,0]).astype("<f8").tobytes()).hexdigest()==info["depth_checksum"]
            rows=source(tables,src,data[:,2])
            result["sections"][scale]=quality(rows,np.full(len(rows),1./len(rows)))
            mid=rows[int(-start/DX)]
            result["centre"]={k:mid.get(k) for k in ("source_survey_id","bathy_coverage",
                               "horizontal_uncert_fixed","vertical_uncert_fixed","survey_date_end")}
        for size in (32,64):
            lam,weights=quadrature(size)
            data,src=identify(atlas,*(lam@lonlat).T)
            count=element["survey"][str(size)]["zero_contributor_fraction"]
            assert abs(weights[data[:,2]==0].sum()-count)<1.e-10
            result["elements"][str(size)]=quality(source(tables,src,data[:,2]),weights)
    return report


if __name__=="__main__":
    root,dest=map(Path,sys.argv[1:3])
    folder=root.parent/"layers219"
    geo=json.loads((dest.parent/"sections.json").read_bytes())
    trial=json.loads((dest.parent/"patch.json").read_bytes())
    tables,receipts=load_tables(folder)
    m=Mesh(root/"bay/sf-bay-delta/published/20261230T2100Z","bay")
    with ExitStack() as stack:
        atlas=Survey(folder,geo["provenance"],stack)
        results=describe(m,folder,geo,trial,atlas,tables)
    encoded=json.dumps(dict(sources=receipts,results=results),indent=2,allow_nan=False)
    with dest.open("x") as fp:
        fp.write(encoded+"\n")
