"""Recombine independently checked transport terms on identical snapshots."""
import csv
from functools import partial
import os
from pathlib import Path
import sys

import numpy as np

import motion
import south
from bank_response import partition, memory, rule

LENGTHS = ("width","spacing","period")
ARMS = ["control"]+[group+"_"+str(k) for group in ("pair","wave","delta") for k in (1,2,3)]


def component(w,g,i,uid,shape,arm):
    a=g.channel_ids.index(uid)
    length=g.net.length[a]
    assert abs(length-shape["length"])<1.e-6 and shape["covered"]==1.
    v=w.volume[i-300:i+1,a].astype(float)
    u=w.flow[i-299:i+1,a].astype(float).mean(axis=1)*length/v[1:]
    prior=g.net.dispersion[a]
    if uid==297:
        return rule(v,u,1-1560/1900,prior,arm)
    speed=abs(u).mean()
    tau=(shape["width"]/speed,length/(shape["nsec"]-1)/speed,12.4206012*3600./(2*np.pi))[arm]
    var=shape["variation"]**2*np.mean(u*u)
    gain=memory(u,tau)
    extra=var*tau*gain/speed
    return dict(prior=prior,extra=extra,seconds=tau,gain=gain,speed=speed,
                variance=var,after=prior+extra,**shape)


def combine(w,g,tr,i,last,name,pool,shapes):
    if name=="control":
        return partition(w,g,tr,i,last,name,pool,shapes)
    group,which=name.split("_")
    if group=="pair":
        active,step,finish=south.pair(w,g,tr,i,last,"different",pool)
    else:
        active,step,finish=partition(w,g,tr,i,last,"delay_"+which,pool,shapes)
    lengths=tr.net.dispersion
    assert tr.net is g.net
    saved=lengths.copy()
    selected=[205,206,213]+([297] if group=="delta" else [])
    coefficients={}
    for uid in selected:
        row=component(w,g,i,uid,shapes[uid],int(which)-1)
        assert row["after"]>0
        lengths[g.channel_ids.index(uid)]=row["after"]
        coefficients[str(uid)]=row

    def report():
        details,total=finish()
        lengths[:]=saved
        details["geometry"]=dict(initial_mass=0.,final_mass=0.,channels=coefficients)
        return details,total
    return active,step,report


def run(case,arms):
    table=Path(os.environ["VAL"])/"bay_reaches_20261229"/"analogue-shape.csv"
    with table.open() as file:
        numeric=("length","width","variation","depth","covered","nsec")
        shapes={int(r["channel"]):{k:float(r[k]) for k in numeric}
                for r in csv.DictReader(file) if r["case"]==case and int(r["channel"]) in (205,206,213,297)}
    assert len(shapes)==4
    motion.partition=partial(combine,shapes=shapes)
    motion.run(case,arms)


if __name__=="__main__":
    run(sys.argv[1],sys.argv[2:] or ARMS)
