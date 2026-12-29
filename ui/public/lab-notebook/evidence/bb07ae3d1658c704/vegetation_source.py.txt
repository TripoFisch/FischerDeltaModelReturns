"""Audit the workbook's Dutch cylinders. Never infer density or stem length from velocity."""
from collections import Counter
from io import BytesIO
import json
from math import pi,sqrt
import os
from pathlib import Path

import openpyxl

from marsh import MC,save,sha

RECEIPT="6bb2e450c362b86f40fa6a4ed87ed4af5a0fd7ccbe2ba77c58722e6f011cdc83"
FILE=Path(os.environ["RESEARCH"],"build","rapid-bed","measurements.bin")
REF=MC/"baptist.json"
D=.008
B=3.
STEMS=[(m,k) for m in (64,256) for k in (.45,.90,1.50)]


def read_archive():
    assert sha(FILE)==RECEIPT and FILE.stat().st_size==127630
    w=openpyxl.load_workbook(BytesIO(FILE.read_bytes()),read_only=True,data_only=True,keep_links=False)
    data=w["Data"]
    header=next(data.values)
    assert header[0:5]==("Q (m3/s)","Slope ( / )","Depth (m)","R (m)","U (m/s)")
    assert (header[8],header[10],header[13],header[15])==("D84 (m)","std_out_3d","d/std_3d","x")
    out=[]
    for i,t in enumerate(data.iter_rows(min_row=177,max_row=443,values_only=True),177):
        q,s,h,r,u=t[:5]
        assert t[8] is None and min(q,s,h,r,u)>0
        assert h>r
        width=2*h*r/(h-r)
        hydraulic=q/(u*h)
        out.append(dict(row=i,h=h,s=s,u=u,q=q,r=r,width_R=width,width_U=hydraulic,
                  sigma=t[10],reported_ratio=t[13],area_check=t[15]))
    return out


def geometry(x):
    fits=[]
    for m,k in STEMS:
        phi=m*pi*D**2/4
        sd=k*sqrt(phi*(1-phi))
        if abs(x["sigma"]/sd-1)<.01:
            fits.append(dict(stems=m,k=k,phi=phi,sd=sd,ratio=x["sigma"]/sd))
    return fits


def appendix():
    # Numerical transcription of Meijer 1998b, rows 1–48, including
    # cylinder diameter and C_D. For replication instructions see note.
    reference=json.loads(REF.read_bytes())
    assert len(reference)==48
    assert [int(row[0]) for row in reference]==list(range(1,49))
    return reference


def compare(item,ref):
    stems,k=item["stems"],item["k"]
    # The nominal geometry was assigned first. Compare published
    # operating conditions with these dimensions. Neither velocity
    # nor the row position determines the geometry.
    same=[(int(i),h,u,c) for i,d,m,z,cd,h,u,c in ref if d==D and m==stems and z==k]
    depth=[(i,u,c) for i,h,u,c in same if abs(h-item["h"])<.005001]
    velocity=[(i,c) for i,u,c in depth if abs(u-item["u"])<.000501]
    v=dict(height_matches=len(depth),velocity_matches=len(velocity),
           test=None,concordance=None,implied_slope=None)
    if len(velocity)==1:
        case,c=velocity[0]
        # The measured speed at tabulated Chézy coefficient and
        # depth implies a slope. Only a consistency check.
        implied=(item["u"]/c)**2/item["h"]
        lower=((item["u"]-.0005)/(c+.005))**2/(item["h"]+.005)
        upper=((item["u"]+.0005)/(c-.005))**2/(item["h"]-.005)
        v.update(test=case,implied_slope=implied,
                 concordance=bool(lower-.000005<=item["s"]<=upper+.000005))
    return v


def bounds(xs):
    out=list(xs)
    return [min(out),max(out)] if out else None


def review():
    data=read_archive()
    ref=appendix()
    rows=[]
    others=[]
    sizes=Counter()
    for x in data:
        h,s,u,q,r=(x[t] for t in ("h","s","u","q","r"))
        deep=h>=.80
        wide=abs(x["width_R"]/B-1)<=.05
        if not (deep and wide):
            others.append(x)
            continue
        fits=geometry(x)
        record=dict(**x,candidates=len(fits),width_cross_check=abs(x["width_U"]/B-1)<=.05,
                    reported_radius_error=abs(x["reported_ratio"]-r/x["sigma"]),
                    extra_depth_ratio=h/x["sigma"],within_table=.001<=s<=.002,
                    discharge_difference=q-B*h*u)
        if len(fits)==1:
            record.update(**fits[0],diameter=D)
            sizes[(record["stems"],record["k"])]+=1
            record.update(compare(record,ref))
        rows.append(record)
    identified=[r for r in rows if r.get("test") is not None]
    overall=dict(selection=len(rows),outside=len(others),other_depth=bounds(x["h"] for x in others),
           outside_wide=[x["row"] for x in others if abs(x["width_R"]/B-1)<=.05],
           outside_deep=[x["row"] for x in others if x["h"]>=.80],
           matched=len(identified),counts=[dict(stems=m,height=z,records=sizes[m,z]) for m,z in STEMS],
           agreement=sum(r["concordance"] for r in identified),
           common_ids=len(set(r["test"] for r in identified)),
           mslip=[r["row"] for r in rows if not r.get("concordance")],
           duplicate_count=len(rows)-len(set((x["h"],x["s"],x["sigma"],x["u"]) for x in rows)),
           table_slope=sum(x["within_table"] for x in rows),
           total_width_residual=max(abs(x[w]/B-1) for w in ("width_R","width_U") for x in rows),
           max_absolute_Q_mismatch=max(abs(r["discharge_difference"]) for r in rows),
           relative_mismatch=max(abs(r["discharge_difference"]/r["q"]) for r in rows),
           ranges={v:bounds(r[v] for r in rows if v in r) for v in
                   ("row","h","s","u","r","q","width_R","width_U","sigma","reported_radius_error",
                    "reported_ratio","extra_depth_ratio","ratio")})
    print(json.dumps(overall))
    save("vegetation-source.json",dict(sheet="Data",file_sha256=RECEIPT,
        dataset_version="10.5281/zenodo.13980276",date="2026-12-29",review=overall,cases=rows))


if __name__=="__main__":review()
