"""Transfer a measured geometry while holding all prior storage controls fixed."""
from functools import partial
import csv
import json
from pathlib import Path
import sys
from unittest.mock import patch

import numpy as np

from control import digest
from gate_check import write
import island_mesh as original
from island_mesh import MTL,LENGTH,LINK
from island_run import run_trial
from stair_terrain import resistance

FOLDER = Path(__file__).resolve().parent
SURVEY = FOLDER.parent/"ryer_terrain_20261231"
NETWORK = FOLDER.parent/"ryer_network_20261231"
TRANSECT = "37134ea53d6a529bb93f195a146e2145d8ea36cb7eb8416c3956425f52cc481e"
CONFIG = ("distributed","equivalent","mesh")
METHODS = ("stair","redistribute","combined","coupled")
MANNING = .0242
DONOR = original.across


def records():
    assert digest(SURVEY/"transects.csv")==TRANSECT
    with (SURVEY/"transects.csv").open() as f:
        obs = np.array([[float(r[k]) for k in ("m","width","area","perimeter")]
                        for r in csv.DictReader(f) if r["usable"]=="True" and r["status"]=="resolved"])
    assert obs.shape==(63,4) and np.all(np.diff(obs[:,0])>0.)
    return obs


def uniform(obs):
    _,width,area,perimeter = obs.mean(axis=0)
    required = resistance(obs[:,2],obs[:,3],MANNING).mean()
    equivalent = MANNING*np.sqrt(required/resistance(area,perimeter,MANNING))
    return width,area,perimeter,float(equivalent)


def rectangle(w,a,p):
    bottom = MTL-a/w
    assert p-2.*a/w>0.
    return [float(bottom),10.],[float(w)]*2,[float(p-2.*a/w),float(p+2.*(10.-MTL))]


def nearest(positions,obs):
    return np.argmin(abs(obs[:,0,None]-np.atleast_1d(positions)),axis=0)


def profiles(variant,obs,donor):
    assert variant in CONFIG
    if variant=="equivalent":
        w,a,p,n = uniform(obs)
        cross = rectangle(w,a,p)
        return n,[cross]*5
    if variant=="mesh":
        return MANNING,[donor]*81
    survey = nearest(np.linspace(0.,LENGTH,81),obs)
    return MANNING,[rectangle(*obs[i,1:]) for i in survey]


def modified(net,run,contact,mode,variant):
    # Let the original constructor establish all contacts and return the old
    # coefficients for the marsh law. Replace only the two stair arms.
    result = DONOR(net,run,contact,mode)
    first,second = [net.channel_ids.index(k) for k in LINK]
    donor = net.channels[first][4][0]
    n,points = profiles(variant,records(),donor)
    step = len(points)//2
    assert step%2==0 and len(points)==2*step+1
    for i,j in enumerate((first,second)):
        u,v,length,rough,_ = net.channels[j]
        assert rough==MANNING
        sections = points[i*step:(i+1)*step+1]
        endpoints = sections[::2]
        net.channels[j] = u,v,length,n,endpoints
        net.midpoints[j] = sections[1::2]
        initial = [run.initial[0][k] for k in (u,v)]
        run.initial[1][j] = np.linspace(*initial,len(endpoints)).tolist(),[0.]*len(endpoints)
    return result


def run(base,reference,out,variant,tasks):
    assert variant in CONFIG
    folder = out/variant
    folder.mkdir(mode=0o700,exist_ok=True)
    with patch.object(original,"across",partial(modified,variant=variant)):
        for label in tasks:
            day,mode = label.split(":")
            assert mode in METHODS
            run_trial(base,reference,folder,day,mode)


def holdout(obs):
    mask = (np.arange(len(obs))+1)%3==0
    train,test = obs[~mask],obs[mask]
    width,area,perimeter,rough = uniform(train)
    nearest_sample = train[nearest(test[:,0],train)]
    for mode,estimate,n in (("distributed",nearest_sample,MANNING),
                            ("equivalent",np.tile([0.,width,area,perimeter],(len(test),1)),rough)):
        measured = resistance(test[:,2],test[:,3],MANNING)
        predicted = resistance(estimate[:,2],estimate[:,3],n)
        for name,x,y in (("area",test[:,2],estimate[:,2]),("resistance",measured,predicted)):
            yield dict(variant=mode,field=name,n=len(test),measured=float(x.mean()),
                       estimate=float(y.mean()),bias=float((y-x).mean()),
                       mae=float(abs(y-x).mean()),rmse=float(np.mean((y-x)**2)**.5))


def shape_summary():
    obs = records()
    with (SURVEY/"summary.csv").open() as f:
        primary = [r for r in csv.DictReader(f) if r["case"]=="primary"]
    for config in CONFIG:
        if config=="mesh":
            n,weight = MANNING,None
        else:
            n,sections = profiles(config,obs,None)
            weight = np.ones(len(sections))
            weight[1:-1:2],weight[2:-1:2] = 4.,2.
            weight /= weight.sum()
        for row in primary:
            level = float(row["tide_m"])
            expected = float(row["mean_resistance"])
            target = float(row["mean_area"])
            if config=="mesh":
                area = float(row["donor_area"])
                loss = float(row["donor_resistance"])
            else:
                areas = np.array([(level-z[0])*w[0] for z,w,p in sections])
                perimeters = np.array([(level-z[0])*2.+p[0] for z,w,p in sections])
                assert np.all(areas>0.) and np.all(perimeters>0.)
                area = float(weight@areas)
                loss = float(weight@resistance(areas,perimeters,n))*LENGTH
            yield dict(variant=config,tide_m=level,roughness=n,
                       area=area,terrain_area=target,area_ratio=area/target,
                       friction=loss,terrain_friction=expected,friction_ratio=loss/expected,
                       mean_tide=abs(level-MTL)<1.e-8)


def summarize(out):
    obs = records()
    shapes = list(shape_summary())
    passable = {r["variant"]:abs(r["area_ratio"]-1.)<=.1 and abs(r["friction_ratio"]-1.)<=.25
                for r in shapes if r["mean_tide"] and r["variant"]!="mesh"}
    out.mkdir(mode=0o700,exist_ok=True)
    write(out/"geometry.csv",shapes)
    write(out/"withheld_sections.csv",list(holdout(obs)))
    (out/"eligible.json").write_text(json.dumps(dict(passed=passable,source=TRANSECT),indent=2)+"\n")


if __name__=="__main__":
    if sys.argv[1]=="geometry":
        summarize(Path(sys.argv[2]))
    else:
        run(*(Path(p) for p in sys.argv[1:4]),sys.argv[4],sys.argv[5:])
