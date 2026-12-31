"""Extend Sturgeon's northern Bay tide into nested inland channels and stores."""
from functools import lru_cache
import argparse
import json
from pathlib import Path
import numpy as np
from pilot import require
from sweep import PANEL, geometry, integrate, panels, starts

# C28 effective inland channels, numbers in run_c28.py from 8 December.
# Length in km, bed elevations and widths in metres. The source openly labels
# its channel count as 18. The builder defines 16 links across 13 nodes.
INLAND=(
    (0,2,7,-9.2,-8.5,620,980,.020),
    (2,5,12,-6.5,-2.8,1400,3900,.023),
    (2,3,18,-7.8,-6.2,340,620,.021),
    (2,3,21,-5.8,-4.8,220,480,.023),
    (3,4,24,-6.2,-4.8,290,520,.022),
    (0,6,3.5,-8.5,-8.2,260,380,.021),
    (6,1,3,-8.2,-8.8,260,380,.021),
    (3,7,22,-5.8,-5.5,240,720,.024),
    (1,7,11,-11.2,-10.8,680,1350,.020),
    (7,9,18,-10.8,-10.2,540,1280,.020),
    (9,12,32,-8.5,-3.8,260,580,.023),
    (7,8,5,-3.6,-2.1,1600,max(2900,(13590000+1350000)/5000),.028),
    (9,10,6,-4.2,-2.4,1500,max(3100,(4050000+14000000)/6000),.028),
    (7,11,26,-6.5,-4.5,380,max(1450,(8900000+22000000)/14000),.024),
    (9,11,25,-6,-4.2,320,1150,.024),
    (11,12,22,-4.5,-3.5,220,520,.025),
)
ARMS=("single","pablo","main","main_pablo","loops","loops_pablo","full","full_pablo","fine")


def slopes(low,high,base,cap):
    result=[]
    for bed in np.linspace(low,high,5):
        z=bed+np.array([0.,.28,.58,1.])*(6.-bed)
        w=np.array([0.,base,cap,1.06*cap])
        p=np.r_[0.,np.cumsum(np.hypot(np.diff(w),2*np.diff(z)))]
        require(np.all(p>=w),"perimeter")
        result.append((z.tolist(),w.tolist(),p.tolist()))
    return result


@lru_cache
def district(folder,arm):
    require(arm in ARMS,"geometry")
    section="pablo" if arm.endswith("pablo") or arm=="fine" else "single"
    n,base=geometry(folder,section)
    if arm in {"single","pablo"}:
        return (n,base),(7,8)
    links=base.copy()
    # Keep each old terminal active as a proper hydraulic junction. Only
    # connected nodes are numbered, so no isolated heads enter the solve.
    names={0:7,1:8}
    for i,(a,b,length,low,high,width,top,roughness) in enumerate(INLAND):
        if arm.startswith("main") and i not in (0,2,4,8,9,10):
            continue
        if arm.startswith("loops") and i in (1,11,12):
            continue
        for end in (a,b):
            if end not in names:
                names[end]=n
                n+=1
        links.append((names[a],names[b],float(length*1000),roughness,slopes(low,high,width,top)))
    return (n,links),(names[4],names[12])


def calculate(folder,case,arm):
    shape,ends=district(folder,arm)
    line,checks=integrate(shape,case["wave"],case["flows"],8 if arm=="fine" else 4,ends)
    checks["std_port_flows_m3s"]=np.std(line[72*4+1:,8:10],axis=0).tolist()
    return line,checks


def replay(folder):
    result={}
    for group in PANEL:
        exclusions={}
        accepted=[]
        for name,case in starts(folder,group):
            if isinstance(case,str):
                exclusions[name]=case
                continue
            case.update(trace={},checks={})
            for arm in ARMS:
                try:
                    trace,checks=calculate(folder,case,arm)
                except (ValueError,RuntimeError) as err:
                    exclusions[name+"-"+arm]=str(err)[:180]
                    continue
                case["trace"][arm]=trace
                case["checks"][arm]=checks
            if len(case["trace"])==len(ARMS):
                accepted.append(case)
        summary=dict(excluded=exclusions,successful={str(c["issue"]):c["checks"] for c in accepted})
        if accepted:
            summary.update(panels(accepted,ARMS,"full_pablo"))
        result[group]=summary
    return result


if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("study",type=Path)
    p.add_argument("out",type=Path)
    args=p.parse_args()
    args.out.write_text(json.dumps(replay(args.study),indent=2,allow_nan=False)+"\n")
