"""Dry, reversed, critical and drowned controls."""
import numpy as np
from section import compare,CREST


def test():
    x = CREST+np.array([0.,.3,.3,.3,.3,.3,.3])
    y = CREST+np.array([-.1,-.2,.2-1.e-8,.2,.2+1.e-8,.25,.3])
    g,c,f,_,_,_ = compare(x,y)
    assert g[0]==c[0]==f[0]==g[-1]==c[-1]==f[-1]==0.
    assert np.all(c[1:-1]>0.)
    np.testing.assert_allclose(c[2:5],f[2:5],rtol=1.e-11,atol=0.)
    assert g[5]<c[5]<f[5]
    for m,d in zip(compare(y,x)[:3],(g,c,f),strict=True):
        np.testing.assert_allclose(m,-d)
    print("Dry, reversal, drowning and critical continuity tests passed.")


if __name__=="__main__":
    test()
