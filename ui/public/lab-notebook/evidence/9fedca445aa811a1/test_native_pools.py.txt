"""Small independent discretization checks, no field or lock data."""
from types import SimpleNamespace

import numpy as np
from native_pools import split, surface, ACRE


def check():
    for j, (area, tidal) in enumerate(((1061,191),(180,96))):
        z, a = surface(j,"tidal")
        _, reference = surface(j,"fixed")
        assert np.all(np.diff(z)>0) and np.all(np.diff(a)>=0)
        np.testing.assert_allclose(np.array(a)/ACRE,[area,area,area+tidal,area+tidal])
        np.testing.assert_allclose(np.array(reference)/ACRE,area+.45*tidal)
    for n in (1,3):
        def section(k):
            return ([0.,1.],[float(1+k),float(3+k)],[1.,4.])
        net = SimpleNamespace(nodes=2, node_ids=[0,1], channels=[(0,1,2000.,.03,
                              [section(2*i) for i in range(n+1)])], channel_ids=[389],
                              midpoints=[[section(2*i+1) for i in range(n)]])
        start = np.linspace(2.,1.,n+1).tolist()
        run = SimpleNamespace(initial=([2.,1.],[(start,start)],[]))
        j = split(net,run,389)
        assert j == 2 and [c[:2] for c in net.channels] == [(0,2),(2,1)]
        assert sum(c[2] for c in net.channels) == 2000.
        assert run.initial[0][-1] == 1.5
        np.testing.assert_array_equal(run.initial[1][0][0][-1],run.initial[1][1][0][0])
        assert net.channels[0][-1][-1] == net.channels[1][-1][0] == section(n)
        assert all(len(m) == len(c[4])-1 for m,c in zip(net.midpoints,net.channels,strict=True))


if __name__ == "__main__":
    check()
