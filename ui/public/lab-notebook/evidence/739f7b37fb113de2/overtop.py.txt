"""Screen the planned overflow threshold. Do not use the index as predicted flow."""
from pathlib import Path
import json
import pickle
import sys

import numpy as np

from control import DAYS, CASES, W, digest
from fdmr_plugins.dsm2.operated_quality import clock_of
from passage import FT,G
from gate_check import write

CREST = 7.*FT
LENGTH = 1000.*FT
NEIGHBORS = {307:((388,1),(389,0)),308:((389,1),(390,0))}


def wetted(section, level):
    z, width, _ = map(np.asarray,section)
    area = np.r_[0.,np.cumsum(.5*np.diff(z)*(width[:-1]+width[1:]))]
    j = np.searchsorted(z,level,side="right")-1
    assert j.min()>=0
    out = area[j]+(level-z[j])*(width[j]+np.interp(level,z,width))*.5
    assert np.min(out)>0.
    return out


def event(head, dt):
    a,b = head[:-1],head[1:]
    delta = b-a
    lower,upper = np.minimum(a,b),np.maximum(a,b)
    wet = np.ones_like(delta)
    wet[upper<=0.] = 0.
    partial = (lower<0.) & (upper>0.)
    wet[partial] = upper[partial]/(upper[partial]-lower[partial])
    pa,pb = np.maximum(a,0.),np.maximum(b,0.)
    # Analytic integral of positive linear head raised to 3/2.
    mean = np.divide(pb**2.5-pa**2.5,2.5*delta,out=((pa+pb)/2)**1.5,where=abs(delta)>1.e-10)
    scale = np.sqrt(G)*(2./3.)**1.5*LENGTH
    selected = np.flatnonzero(head>0)
    return dict(samples=int(np.sum(head[1:]>0)),hours=float(np.sum(wet)*dt/3600.),
                first_above_h=float(selected[0]*dt/3600.) if len(selected) else None,
                last_above_h=float(selected[-1]*dt/3600.) if len(selected) else None,
                max_head_m=float(head.max()),peak_index_m3s=float(scale*max(0.,head.max())**1.5),
                total_index_m3=float(scale*dt*mean.sum()))


def windows(day):
    assert day in DAYS
    path = (W if day=="11-19" else W/day)/"network.pickle"
    assert digest(path)==CASES[day]["water_sha256"]
    with path.open("rb") as f:
        g,w,channels,z = pickle.load(f)
    t = clock_of(g,w)
    span = np.flatnonzero((t >= CASES[day]["issue"]) & (t<=CASES[day]["last"]))
    assert np.all(np.diff(t[span])==300) and t[span[0]]==CASES[day]["issue"]
    for node,arms in NEIGHBORS.items():
        levels, velocity = [],[]
        for code,end in arms:
            j = g.channel_ids.index(code)
            assert g.node_ids[(g.net.up,g.net.down)[end][j]]==node
            col = -end
            surface = z[j][span,col].astype(float)
            area = wetted(channels[j][4][col],surface)
            levels.append(surface)
            velocity.append(w.flow[span,j,end].astype(float)/area)
        np.testing.assert_allclose(levels[0],levels[1],atol=1.e-4,rtol=0.)
        head = levels[0]-CREST
        kinetic = np.max(np.square(velocity),axis=0)/(2.*G)
        for mode,h in (("surface",head),("lower",head-.10),("upper",head+.10),("approach",head+kinetic)):
            yield dict(day=day,node=node,mode=mode,steps=len(head)-1,peak_stage_m=float(levels[0].max()),
                       peak_speed_ms=float(np.max(np.abs(velocity))),**event(h,300.))


def basins(solver,spur):
    for file,key in ((solver,"tidal"),(spur,"mapped")):
        info = json.loads((file/"receipt.json").read_bytes())
        for day in DAYS:
            entry = info[day]["details"][key]
            if entry["solver"] and entry["balances"]:
                _,upper = entry["surfaces"][0]["level_range_m"]
                yield dict(day=day,method=key,complete=True,all_steps_including_warmup_max_m=upper,
                           interval="excluded" if upper<=CREST else "unresolved")
            else:
                yield dict(day=day,method=key,complete=False,all_steps_including_warmup_max_m=None,
                           interval="unavailable")


if __name__=="__main__":
    out = Path(sys.argv[1])
    if len(sys.argv)==2:
        out.mkdir(mode=0o700)
        write(out/"river.csv",[r for d in DAYS for r in windows(d)])
    else:
        write(out/"surfaces.csv",list(basins(Path(sys.argv[2]),Path(sys.argv[3]))))
