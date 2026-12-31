"""Synthetic checks of the exact branch order, footprints and pressure losses."""
from types import SimpleNamespace
import numpy as np

from mapped import controls, section, locations, attach, OPTIONS, NULL, FT


def example():
    def cross(x):
        return ([-2.,1.],[30.+x,36.+x],[30.+x,38.+x])
    net = SimpleNamespace(nodes=2, node_ids=[308,316], channel_ids=[390],
                          channels=[(0,1,5629.,.03,[cross(x) for x in (0,2,4,6)])],
                          midpoints=[[cross(x) for x in (1,3,5)]],
                          links=[], pools=[], pool_names=[], pool_columns=[], flooded=[])
    run = SimpleNamespace(stage=[],params=[],initial=([2.,1.],[([2.,1.8,1.4,1.],[10.,8.,6.,5.])],[[2.]]))
    specs = dict(gates=[1], gate_elements=[(0,"dummy")])
    return net, run, SimpleNamespace(), specs


def check():
    np.testing.assert_allclose(controls(.03,16),controls(.03,32),atol=0.,rtol=1.e-6)
    for name in OPTIONS:
        net, run, op, specs = example()
        attach(net,run,op,specs,name)
        assert op.sections is net.channels
        assert len(run.initial[1])==len(net.channels)
        assert len(run.initial[2])==len(net.pools)+1
        assert len(run.initial[0])==net.nodes
        assert net.channels[0][0]==0 and net.channels[4][1]==1
        f = np.cumsum([c[2] for c in net.channels[:5]])/5629.
        a,b = locations(name)
        np.testing.assert_allclose(f,[1/3,a,2/3,b,1.])
        ids = [c[1] for c in net.channels[:5]]
        for j,nd in enumerate(ids[:-1]):
            assert net.channels[j+1][0]==nd
            assert run.initial[1][j][0][-1]==run.initial[0][nd]
            assert run.initial[1][j][1][-1]==run.initial[1][j+1][1][0]
        if name.startswith("plain"):
            assert not net.pools and specs["gate_elements"]==[(0,"dummy")]
            continue
        assert specs["gate_elements"]==[(2,"dummy")]
        assert len(net.pools)==2 and len(net.pool_columns)==2
        assert locations(NULL.get(name,"plain"))==locations(name)
        assert net.pools[0][1][0][0]==ids[1]
        assert net.pools[0][1][1][0]==net.pools[1][1][1][0]
        if name=="direct":
            assert net.pools[1][1][0][0]==ids[3]
        else:
            assert net.channels[-1][0]==ids[3]
            assert net.channels[-1][1]==net.pools[1][1][0][0]
            z,w,_=section(name)
            assert z[0] in (-5*FT,-6.5*FT,-8*FT)
            assert np.isclose(w[2],{"shallow":24.,"deep":41.}.get(name,38.))
            assert run.initial[1][-1][1]==[0.,0.]


if __name__=="__main__":
    check()
