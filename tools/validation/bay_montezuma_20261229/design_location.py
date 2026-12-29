"""Locate the five proposed Bradmoor cuts using 2022 imagery, before hydraulic snapping."""
from itertools import combinations
from zipfile import ZipFile
import hashlib
import json

import numpy as np
from PIL import Image
from pypdf import PdfReader

from bradmoor import IN, CH, NAIP, load_footprint
from marsh import HERE, MC, save, sha

# Coordinates reference the plan image directly as stored in the PDF and
# the NAIP export. x right, y down. The cut centers are excluded from TIE.
TIE={
    "north crown":[655,18,437,168],
    "northeast haunch":[854,233,523,261],
    "east levee elbow":[995,399,582,334],
    "access crossing":[1215,813,678,515],
    "southeastern tip":[1112,970,635,582],
    "south tip":[586,989,405,592],
    "southwestern elbow":[229,782,250,501],
    "northwestern corner":[237,296,251,290],
    "western berm junction":[320,278,288,281],
    "western bend start":[166,428,222,345],
}
# Centers of the red exterior crossing hatches. EB2, EB5 and EB8 are
# separated from their text or structure labels. Internal cuts IB are separate.
EB={"EB1":[596,45],"EB2":[770,161],"EB5":[952,779],"EB6":[772,858],"EB8":[386,895]}


def design():
    base=MC/"registration"
    evidence=json.loads((base/"receipt.json").read_bytes())
    for n,r in evidence.items():
        if r["available"]:
            assert r["sha256"]==sha(base/n)
    assert evidence["orthophoto.jpg"]["url"]==NAIP
    pdf=PdfReader(base/"project.pdf")
    [img]=list(pdf.pages[10].images)
    assert img.image.size==(1910,1040)
    assert Image.open(base/"orthophoto.jpg").size==(895,901)
    poly,at,utm=load_footprint()
    def xy(u):return np.array(utm.transform(*at(*u)))
    raw=np.array(list(TIE.values()))
    A=np.c_[raw[:,:2],np.ones(len(raw))]
    b=raw[:,2:]
    coef,_,rank,_=np.linalg.lstsq(A,b,rcond=None)
    assert rank==3
    errors={}
    for i,key in enumerate(TIE):
        keep=np.arange(len(A))!=i
        fit=np.linalg.lstsq(A[keep],b[keep],rcond=None)[0]
        errors[key]=dict(pixels=TIE[key],error_m=np.linalg.norm(xy(A[i]@coef)-xy(b[i])),
                         held_m=np.linalg.norm(xy(A[i]@fit)-xy(b[i])))
    maxerr=max(q["held_m"] for q in errors.values())
    matches=json.loads((HERE/"map-comparison.json").read_bytes())
    grid=json.loads((HERE/"bradmoor-grid.json").read_bytes())
    out=dict(source=evidence,pdf_image_sha256=hashlib.sha256(img.data).hexdigest(),
             transform=coef.tolist(),ties=errors,max_held_m=maxerr,threshold_m=60,
             resolution_ok=maxerr<=60,uncertainty_m=max(60,maxerr),positions={})
    with ZipFile(IN/"extract.zip") as z:
        river=json.loads(z.read("geometry.json"))
    nodes={int(r["id"]):np.array(utm.transform(r["lon"],r["lat"])) for r in river["nodes"]}
    lines={e["id"]:s for e,s in zip(river["elements"],river["lines"],strict=True) if e["id"] in CH}
    loc={}
    from shapely import Point, LineString
    axes={n:LineString(list(zip(*utm.transform(*np.asarray(s).T)))) for n,s in lines.items()}
    for n,c in EB.items():
        uv=np.r_[c,1]@coef
        p=loc[n]=xy(uv)
        d=lambda x:np.linalg.norm(p-np.array(x))
        side=out["positions"][n]=dict(plan_pixels=c,naip_pixels=uv.tolist(),lon_lat=list(at(*uv)),
              UTM10=p.tolist(),shore_m=poly.exterior.distance(Point(p)),nodes_m={k:d(nodes[k]) for k in (406,409,410)},
              axes_m={k:l.distance(Point(p)) for k,l in axes.items()},
              contacts_m={chr(65+i):d([m["ref"]["x"],m["ref"]["y"]]) for i,m in enumerate(matches)})
        for k,spots in grid["spots"].items():
            side[k+"_offsets_m"]=[d(utm.transform(q["lon"],q["lat"])) for q in spots]
    out["separations_m"]={a+"-"+b:np.linalg.norm(loc[a]-loc[b]) for a,b in combinations(loc,2)}
    return out


if __name__=="__main__":
    out=design()
    save("design-location.json",out)
    print("max held",out["max_held_m"])
    for n,d in out["positions"].items():
        print(n,np.round(d["naip_pixels"],2),np.round(d["lon_lat"],6),
              "agency",np.round(list(d["contacts_m"].values())),"nodes",np.round(list(d["nodes_m"].values())),
              "axes",[(k,round(v)) for k,v in d["axes_m"].items() if v<350])
