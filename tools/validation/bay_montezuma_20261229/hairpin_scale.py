"""Width-derived energy and mixing bounds for the only supported bend pair."""
import hashlib
import json
import math

import h5py
import numpy as np
from fdmr_plugins.transport import CELL_LENGTH

from marsh import package, HERE, save, sha
from marsh_axis import table_section, weighted


def coefficient(sec,n,L):
    w,a,p=[float(sec[key]) for key in ("width","area","perimeter")]
    R=a/p
    d=a/w
    ng=n*math.sqrt(9.80665)
    vs=R**(2/3)/(ng*math.sqrt(d))
    ell=.011*vs*w*w/d
    x6=1.8*(w/2)**2*vs/R
    s=6*L/x6
    factor=1+math.expm1(-s)/s
    assert 0<factor<1 and ell>0 and d>=R>0
    return dict(velocity_ratio=vs,depth=d,radius=R,long_m=ell,
                long_radius_m=ell*math.sqrt(d/R),fickian_m=x6,
                developed=factor,finite_m=factor*ell)


def load(c):
    d=json.loads((HERE/"west-transects.json").read_bytes())["stations"]["479"]
    path=package(c)/("run" if c!="nov19" else "20261119T1200Z-asof")/"output/hist_fc_mss.h5"
    with h5py.File(path) as h:
        channel=h["hydro/input/channel"][:]
        i=list(channel["chan_no"]).index(479)
        row=channel[i]
        L,n,E=[float(row[key])*m for key,m in (("length",.3048),("manning",1.),("dispersion",.3048))]
        assert d["up"]==row["upnode"] and d["down"]==row["downnode"]
        np.testing.assert_allclose(d["hydraulic_m"],np.linspace(0,L,5),atol=1e-5)
        sec=h["hydro/geometry/virtual_xsect"]
        pieces=[]
        for j in range(0,len(sec),1800):
            rows=sec[j:j+1800]
            mask=rows["chan_no"]==i+1
            if mask.any():
                pieces.append(rows[mask])
        sel=np.concatenate(pieces)
    digest=hashlib.sha256(b"".join(sel[k].tobytes() for k in sel.dtype.names)).hexdigest()
    data=dict(length=L,original=n,dispersion_m=E,sha256=digest,levels={})
    vs=[sel[sel["vsecno"]==k] for k in sorted(set(sel["vsecno"]))]
    assert len(vs)==5
    for j,z in enumerate((.5,1.,1.5)):
        sections=[table_section(x,z) for x in vs]
        np.testing.assert_allclose([x["width"] for x in sections],np.array(d["width_m"])[:,j],atol=1.e-5)
        avg=weighted(sections,[1,4,2,4,1])
        data["levels"][str(z)]=dict(mean=avg,formula=coefficient(avg,n,L),
                    varying=[coefficient(v,n,L) for v in sections])
    return data


def declare():
    main=load("aug19")
    assert main==load("nov19")
    path=HERE/"western-orientation.json"
    geo=json.loads(path.read_bytes())["479"]["values"]
    prices={m:{k:float(np.mean([item["cost"][k] for item in v["turns"]]))
                for k in ["original","sharp"]} for m,v in geo.items()}
    assert all(len(v["turns"])==4 for v in geo.values())
    changes={k:v["original"]-prices["original"]["original"] for k,v in prices.items() if k!="original"}
    assert min(changes.values())>0
    amount={"increment":changes["center"],"separation":prices["center"]["sharp"]}
    n=main["original"]
    L=main["length"]
    assert min(amount.values())>0
    for level,rec in main["levels"].items():
        x=rec["formula"]
        fac=x["radius"]**(4/3)/(2*9.80665*L)
        rec["losses"]={k:math.sqrt(n*n+K*fac) for k,K in amount.items()}
        print(level,x,rec["losses"])
    faces=int(max(2,np.round(L/CELL_LENGTH)))-1
    central=main["levels"]["1.0"]
    x=central["formula"]
    eligible=faces>=1 and any(abs(x[key]-main["dispersion_m"])>.01*main["dispersion_m"]
                              for key in ["long_m","finite_m"])
    main.update(source_angles=sha(path),prices=prices,changes=changes,amount=amount,cell_length=CELL_LENGTH,
                faces=faces,scalar_resolved=eligible)
    print("reference",n,L,main["dispersion_m"],"extra loss",amount,"faces",faces)
    save("hairpin-scale.json",main)


if __name__=="__main__":
    declare()
