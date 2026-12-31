"""Check geometry, dry, drowned and reverse flow, pressure symmetry and temporal weights."""
from types import SimpleNamespace
import numpy as np
from overflow import ideal,integrate,CREST,LENGTH,G


def test():
    hi = CREST+np.array([-.3,.4,.4,.4,.6])
    lo = CREST+np.array([-.7,-.2,.2,.4,.5])
    actual,free,h,tail,_ = ideal(hi,lo,CREST)
    base = np.sqrt(G)*(2.*h/3.)**1.5*LENGTH
    reverse = ideal(lo,hi,CREST)[0]
    np.testing.assert_allclose(actual,-reverse)
    np.testing.assert_allclose(free,base*np.sign(hi-lo))
    assert actual[0]==actual[3]==0. and actual[1]==free[1]
    np.testing.assert_allclose(actual[2]/free[2],1/np.sqrt(2.))
    assert np.all((actual>=0.)&(actual<=free)) and np.all(tail<=h)
    run = SimpleNamespace(dt=300.,theta=.6)
    q = np.array([[0.],[4.],[-1.]])
    parts = {1:[(100.,np.array([0.]),np.array([0.,-2.])),(200.,np.array([0.]),np.array([0.,4.]))]}
    got = integrate(q,run,parts,0)
    np.testing.assert_allclose(got[:,0],[(-1.2+2.*(-.8+2.4))/3.,1.])
    print("Reversible weir and split-step tests passed.")


if __name__=="__main__":
    test()
