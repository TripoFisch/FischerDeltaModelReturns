"""Combine disjoint receiver banks with already registered local physics."""
from unittest.mock import patch

import numpy as np
import bank_response
import pairing
from eligible import FRONT


def combine(case,g,tr,i,last,name,pool,donors,section,amount):
    water,step_banks,finish_banks=case
    # Use the same six shape fields as the archived local trial.
    donors={uid:{k:v for k,v in row.items() if k not in ("positive","negative")}
            for uid,row in donors.items()}
    is_link=name.startswith("link")
    front=.3722 if is_link else FRONT[int(name[-1])-1]
    base=bank_response.pressure

    def storage(w,grid,first,end,j,is_pool,shape,z):
        assert z==0 and first==i and end==last
        held,note=base(w,grid,first,end,j,is_pool,shape,z)
        if is_pool:
            note["front_fraction"]=front
            note["area"]=1.255e6*(1-front)
            if front==.3722:
                return held,note
            v=w.pool_volume[first-300:end+1,j].astype(float)
            equilibrium=v*note["area"]/2.387e6
        elif is_link:
            assert grid.channel_ids[j]==205
            v=w.volume[first-300:end+1,j].astype(float)
            equilibrium=amount(section,v,name)
        else:
            return held,note
        held=bank_response.relax(equilibrium,note["seconds"])[300:]
        now=equilibrium[300:]
        moved=np.diff(held)
        assert np.min(held)>=0 and np.min(v[300:]-held)>0
        assert np.min(v[301:]-held[:-1])>0 and abs(moved).sum()>0
        note.update(opposite=abs(moved[moved*np.diff(now)<0]).sum()/abs(moved).sum(),
                    tail=abs(moved[np.diff(now)==0]).sum()/abs(moved).sum(),
                    gap=np.max(abs(held-now)))
        return held,note

    law="delta_1" if name=="link_3" else "wave_1"
    with patch.object(bank_response,"pressure",storage):
        active,step_local,finish_local=pairing.combine(water,g,tr,i,last,law,pool,donors)

    def step(j,b):
        step_banks(j,b)
        step_local(j,b)

    def finish():
        edges,_=finish_banks()
        nearby,total=finish_local()
        assert not set(edges["banks"]["channels"])&set(donors)
        return {**edges,**nearby},total
    return active,step,finish
