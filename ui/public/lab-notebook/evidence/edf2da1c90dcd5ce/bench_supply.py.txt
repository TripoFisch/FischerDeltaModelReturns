"""Targeted array, direction, clock and support checks without archived data."""
from types import SimpleNamespace
import numpy as np

from corridor import reverse, transit
from verify_supply import stats


def check():
    # The most direct channel is slower than the two segments in series.
    cost,path=reverse({3:[(1,8.),(2,2.)],2:[(1,3.)],1:[(3,1.)]},3)
    assert cost[1]==5. and path[1]==[2,3]
    nodes=[11,("split",9),171,12,13,14]
    net=SimpleNamespace(up=[0,2,2,4,5],down=[1,1,3,2,2])
    w=SimpleNamespace(flow=np.ones((320,5,2)),volume=np.full((320,5),3600.))
    w.flow[:150,1,:]=-1.   # The second link conveys to 171 only half the time.
    w.volume[:,3]=0.       # Dry. No transport despite a stale face sample.
    w.flow[:,4,0]=-1.      # Opposing equal face flows cancel.
    w.flow[300:]*=-1.e6    # Future changes must have no effect.
    d,p=transit(nodes,net,w,299)
    assert set(d)=={11,171}
    assert abs(d[11]-3.)<1.e-12 and p[11]==[str(nodes[1]),171]
    assert d[171]==0. and p[171]==[]
    w.flow[300:]=0.
    assert (d,p)==transit(nodes,net,w,299)
    sample=dict(n=80,observed=100,control=108,bias=8,gap=-1,split_gap=0,initial=6,
                supplied=101,unit=.91,drains=1,vernalis=90,other=10,
                interval=105,balanced=108,nearby=104)
    out=stats([sample,dict(sample,n=100,supplied=105,initial=2)])
    assert out["n"]==180 and out["supplied_above"]==2 and out["supplied_robust"]==1
    assert out["initial_above"]==0 and out["trials"]["nearby"]["rms"]==4.
    assert stats([])==dict(n=0,blocks=0)
    print("Transport direction, dry links, future clock, path order, block weights and thresholds passed.")


if __name__=="__main__":
    check()
