"""Independent extra spreading from section width contrasts."""
import csv
from functools import partial
import os
from pathlib import Path
import sys

import numpy as np

import motion
from bank_response import memory, partition

ARMS = ["width","spacing","period"]


def spread(w,g,tr,i,last,name,pool,shapes):
    active,step,finish=partition(w,g,tr,i,last,"control",pool,shapes)
    rows={}
    for uid,r in shapes.items():
        k=g.channel_ids.index(uid)
        length=g.net.length[k]
        assert abs(length-r["length"])<1e-6 and r["covered"]==1 and r["nsec"]>=2
        alpha=g.net.dispersion[k]
        u=w.flow[i-299:i+1,k].astype(float).mean(axis=1)*length/w.volume[i-299:i+1,k]
        speed=abs(u).mean()
        tau={"width":r["width"]/speed,"spacing":length/(r["nsec"]-1)/speed,
             "period":12.4206012*3600./(2*np.pi)}[name]
        var=r["variation"]**2*np.mean(u*u)
        gain=memory(u,tau)
        extra=var*tau*gain/speed
        assert extra>=0 and np.isfinite(extra)
        g.net.dispersion[k]+=extra
        rows[str(uid)]=dict(prior=alpha,extra=extra,seconds=tau,gain=gain,
                            speed=speed,variance=var,after=g.net.dispersion[k],**r)

    def report():
        _,combined=finish()
        assert all(g.net.dispersion[g.channel_ids.index(int(k))]==r["prior"] for k,r in rows.items())
        return {"width":dict(initial_mass=0.,final_mass=0.,channels=rows)},combined
    return active,step,report


if __name__=="__main__":
    for case in sys.argv[1:]:
        table=Path(os.environ["VAL"])/"bay_reaches_20261229"/"analogue-shape.csv"
        with table.open() as file:
            rows={int(r["channel"]):{v:float(r[v]) for v in
                  ("length","width","variation","covered","nsec")}
                  for r in csv.DictReader(file) if r["case"]==case and int(r["channel"]) in (205,206,213)}
        assert len(rows)==3
        motion.partition=partial(spread,shapes=rows)
        motion.run(case,ARMS)
