"""Apply the local water partitions to the six fixed development histories."""
from functools import partial
from math import sqrt
from unittest.mock import patch
import json
from pathlib import Path
import sys
import numpy as np

import motion
import bank_response
from eligible import select
from section_trial import amount, setup, edge, ROOT
from local_water import combine
from strip_depth import calculate, inventory, diffusion
from margin_water import Lateral, Passage, sizes
from fragility import report

LAW=("depth","shear","reach","tongue")
ARMS=["control"]+[k+"_"+str(j) for k in LAW for j in (1,2,3)]


def extra(w,g,tr,i,last,name,curves,original):
    # Make additional compartments only after all earlier width coefficients
    # have been computed from untouched prelaunch volumes.
    sides=[]
    if name.startswith("reach"):
        for uid in ([206,213,297] if name=="reach_3" else [206,213]):
            if uid not in curves:
                continue
            a=g.channel_ids.index(uid)
            n=int(g.net.n[a])
            cells=slice(g.net.first[a],g.net.first[a]+n)
            x,f,s=curves[uid]
            v=w.volume[:,a]
            full=v[i:last+1].copy()
            goal=inventory(curves[uid],v[i-300:last+1],name)
            seconds=s["length"]/sqrt(9.81*s["depth"])
            held=bank_response.relax(goal,seconds)[300:]
            assert held.min()>=0. and np.min(full-held)>0.
            blend=diffusion(original,g,a,i,last,curves[uid],name)
            v[i]-=held[0]
            v[i+1:last+1]-=held[:-1]
            assert v[i:last+1].min()>0.
            tr.v[cells]-=held[0]/n
            zone=Lateral(held/n,tr.c[cells],blend)
            sides.append([str(uid),cells,zone,n,full,0.,seconds])

    def update(j,b):
        for item in sides:
            _,cells,zone,n,full,err,_=item
            m=b.v[cells]
            zone.move(j,m,b.c[cells])
            item[5]=max(err,abs(m.sum()+n*zone.water-full[j]))

    def inspect():
        return {uid:dict(zone.receipt(n,g.dt,err),seconds=sec)
                for uid,_,zone,n,_,err,sec in sides}
    return update,inspect


def experiment(w,g,tr,i,last,name,pool,c,cache):
    if not cache:
        rows,donors,sections,meta=setup(c,w,g,i)
        curves=calculate(c,w,g,i,donors)
        cache.extend([rows,donors,sections,curves])
    rows,donors,sections,curves=cache
    if name=="control":
        return bank_response.partition(w,g,tr,i,last,name,pool,{})
    ids=select(rows,{},"surface_2")
    remote=edge(w,g,tr,i,last,pool,"surface_2",ids,sections)
    a=g.channel_ids.index(205)
    prior=tr.net.dispersion[a]
    apply=not(name=="reach_1" or name.startswith("tongue")) and 205 in curves
    gain=diffusion(w,g,a,i,last,curves.get(205),name) if apply else None
    original=bank_response.Side

    def storage(curve,v,label):
        if apply:
            return inventory(curves[205],v,name)
        return amount(curve,v,label)

    def zone(v,x,order):
        if order=="recent" and name.startswith("tongue"):
            return Passage(v,x,sizes(name))
        if order=="mixed" and apply:
            return Lateral(v,x,gain)
        return original(v,x,order)

    with patch.object(bank_response,"Side",zone):
        water,step,finish=combine(remote,g,tr,i,last,"link_1",pool,donors,sections[205],storage)
    if name=="shear_3":
        tr.net.dispersion[a]=prior
    update,inspect=extra(water,g,tr,i,last,name,curves,w)

    def move(k,b):
        step(k,b)
        update(k-i,b)

    def done():
        values,whole=finish()
        if name=="shear_3":
            applied=values["geometry"]["channels"]["205"]
            applied.update(after=prior,extra=0.)
        values.update(inspect())
        return values,whole
    return water,move,done


def run(c,arms):
    # The observer sees the completed station output, after the solve returns.
    # No gauge series, residual or uncertainty test enters a prediction.
    direct=motion.direct
    solver=motion.qd.run
    start={}
    def load(case):
        state,obs,codes=direct(case)
        start.update(t=state[6][state[3]],codes=codes)
        return state,obs,codes

    with np.load(motion.rt.HERE/(c+"-margin.npz")) as o:
        base,t=o["y"],o["t"]
    with np.load(motion.rt.PRIOR/(c+"-observed.npz")) as o:
        actual=o["actual"]
        np.testing.assert_array_equal(o["t"],t)
    queue=list(arms)
    def observer(*args,**kwargs):
        result=solver(*args,**kwargs)
        if 'assimilate' not in kwargs:
            return result
        name=queue.pop(0)
        if name!="control":
            report(c,name,actual,base,result[1],start["codes"],t,start["t"])
        return result
    with patch.object(motion,"partition",partial(experiment,c=c,cache=[])), \
         patch.object(motion.qd,"run",observer),patch.object(motion,"direct",load):
        motion.run(c,arms)
    assert not queue
    original=json.loads((ROOT/"bay_bank_excursion_20261229/profiles.json").read_bytes())[c]
    assert json.loads(Path(c+"-inventory.json").read_bytes())==original


if __name__=="__main__":
    for case in sys.argv[2:]:
        run(case,ARMS if sys.argv[1]=="all" else sys.argv[1].split(","))
