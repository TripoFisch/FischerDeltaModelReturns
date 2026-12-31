"""Verify limiting behavior and both one-sided derivatives away from nonsmooth cases."""
import numpy as np

from device_local import CREST,K,law,reference,solve


def check():
    a = CREST+np.array([-.1,.1,.1,.2,.3,-.1,.075])
    b = CREST+np.array([-.3,.1,-.1,.3,.2,.1,.045])
    f,db,square,*_ = law(a,b)
    np.testing.assert_allclose(f,-law(b,a)[0],atol=0.,rtol=0.)
    assert f[0]==f[1]==0. and f[3]<0.<f[4]
    assert np.isneginf(db[1]) and square[1]<0.
    np.testing.assert_allclose(f[2],K*.1**1.5,rtol=1.e-12)
    eps = 1.e-7
    p,m = law(a,b+eps)[0],law(a,b-eps)[0]
    good = np.isfinite(db)
    np.testing.assert_allclose(db[good],((p-m)/(2.*eps))[good],rtol=1.e-7,atol=1.e-7)
    np.testing.assert_allclose(square[good],((p*abs(p)-m*abs(m))/(2.*eps))[good],rtol=1.e-7,atol=1.e-7)
    seed = np.r_[0.,f[:-1]]
    for slope in (np.zeros_like(f),np.full_like(f,4.e-5)):
        expected = reference(a,b,seed,slope)
        np.testing.assert_allclose(expected,law(a,b+slope*(expected-seed))[0],atol=3.e-10,rtol=0.)
        q,n,done,passed,*_ = solve(a,b,seed,slope,"guarded_local")
        assert np.all(done&passed) and np.max(n)<=40
        np.testing.assert_allclose(q,expected,atol=1.e-7,rtol=0.)
    print("Free, dry, reversing, drowned, equal wet, both derivatives and bounded storage passed.")


if __name__=="__main__":
    check()
