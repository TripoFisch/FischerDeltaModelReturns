"""Record forcing support for the external laboratories. Untrusted spreadsheets, values only."""
from collections import Counter
from io import BytesIO
import json
import numpy as np
import openpyxl

from vegetation_files import ROOT
from marsh import HERE,sha,save

FILE=HERE/"vegetation-receipts.json"
DATA=json.loads(FILE.read_bytes())["data"]


def workbooks(case):
    for item in DATA[case]["archive"]:
        if "local" not in item:continue
        p=ROOT/case/item["local"]
        assert sha(p)==item["sha256"]
        yield item,openpyxl.load_workbook(BytesIO(p.read_bytes()),read_only=True,data_only=True,keep_links=False)


def bounds(a):
    values=[x for x in a if isinstance(x,(float,int))]
    return [min(values),max(values)] if values else None


def andong():
    _,w=next(workbooks("andong"))
    hydraulic=list(w.worksheets[0].values)[5:11]
    positions=[dict(station=t[0],distance=t[1],area=t[3],level=t[6],deep=t[9],bench=t[10],
                    whole=t[12],main=t[13],overbank=t[14]) for t in hydraulic]
    params=next(w.worksheets[2].iter_rows(min_row=6,max_row=6,values_only=True))
    return dict(stations=positions,discharge=[v[2] for v in hydraulic if v[2] is not None],
                bed_slope=hydraulic[0][17],surface=hydraulic[0][18],friction=hydraulic[0][19],
                cylinders=params[1],vegetated_width=params[2],vegetated_length=params[3],diameter=params[4],
                spacing=params[5],stem_density=params[6],area_fraction=params[7])


def square():
    # Oukacine et al., Table 1. Velocity and target elevation are
    # rounded. Take discharge as the one response for each test.
    published={42:(.025,.0016,.064),93:(.055,.0033,.060),98:(.058,.0038,.065),148:(.088,.0103,.117)}
    geometry=dict(length=17.25,width=1.,bed_slope=.00105,spacing=.143,side=.064,
             rows=119,each=7,count=833,grass=.005,emergent_height=.0592)
    out={}
    for item,w in workbooks("square"):
        s=w.worksheets[0]
        data=[v for v in s.iter_rows(min_row=3,values_only=True) if all(isinstance(x,(float,int)) for x in v[:2])]
        x,z=np.array([v[:2] for v in data]).T
        if s.title=="k":
            geometry.update(k_mean_mm=z.mean(),min_max_k_mm=bounds(z),k_count=len(z))
            continue
        assert s.title=="H"
        key=int(item["name"].split(".")[0][2:])
        h,q,u=published[key]
        support=(x>=4)&(x<=14)
        assert support.sum()>=3
        fit=np.polyfit(x[support],z[support]/1.e3,1)
        out[str(key)]=dict(reference_h=h,q=q,uncertainty_q=.00016,bulk=u,
            nominal_ratio=q/h,points=len(x),position_m=bounds(x),read_depth_mm=bounds(z),
            overall_mm=z.mean(),interior_points=support.sum(),interior_mean_mm=z[support].mean(),
            lateral_meter_velocity_profiles=list(w.sheetnames[1:]),
            interior_water_slope=geometry["bed_slope"]-fit[0])
    return dict(geometry=geometry,cases=out)


def woody():
    _,w=next(workbooks("woody"))
    samples={}
    for index in (0,2):
        s=w.worksheets[index]
        rows=list(s.iter_rows(min_row=2,values_only=True))
        head=rows[0]
        qid,uid=((4,10) if index==0 else (1,3))
        data=[t for t in rows[1:] if isinstance(t[qid],(float,int)) and isinstance(t[uid],(float,int))]
        samples[str(index)]=dict(worksheet=s.title,samples=len(data),q_l_s=bounds(t[qid] for t in data),
                              speed=bounds(t[uid] for t in data),labels=Counter(str(t[2 if not index else 0]) for t in data),
                              distinct_support=[sum(t[j] is not None for t in data) for j in range(len(head))])
        print(index,list(enumerate(head)))
        print(index,data[-1])
    return samples


if __name__=="__main__":
    a=andong()
    s=square()
    v=woody()
    save("vegetation-controls.json",dict(receipt=sha(FILE),andong=a,square=s,woody=v))
