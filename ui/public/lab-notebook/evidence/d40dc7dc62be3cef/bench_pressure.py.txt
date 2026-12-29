"""Closed-form tests of the pressure and memory reductions."""
from math import pi
import numpy as np

from bank_response import relax, memory, rule


def pressure():
    # A constant input must remain constant. A linear ramp has a known lag.
    t=np.arange(300)*300.
    x=2+t*0.01
    for tau in [100.,2500.,18000.]:
        expected=x-.01*tau*(1-np.exp(-t/tau))
        np.testing.assert_allclose(relax(x,tau),expected,rtol=1.e-13)
        for count in (1,2):
            np.testing.assert_array_equal(relax(np.ones(30),tau,count),np.ones(30))
            y=np.sin(t/7100.)**2
            out=relax(y,tau,count)
            assert min(out)>=0 and max(out)<=max(y)
            # Changing a future input cannot affect the current value.
            w=y.copy()
            w[80:]=0
            np.testing.assert_array_equal(relax(w,tau,count)[:80],out[:80])


def periodic():
    n=300
    x=np.arange(n)*2*pi/n
    u=1+2*np.cos(2*x)+3*np.sin(7*x)
    for tau in [1.,1000.,25000.]:
        r=2*pi*tau/(300*n)
        expected=(1+2/(1+4*r*r)+4.5/(1+49*r*r))/7.5
        assert abs(memory(u,tau)-expected)<1.e-13
        assert abs(memory(-u,tau)-expected)<1.e-13
        assert abs(memory(np.roll(u,71),tau)-expected)<1.e-13
    v=2+np.cos(np.r_[x,2*pi])
    for law in range(3):
        assert abs(rule(v,np.ones(n),.2,110.,law)["gain"]-1.)<1.e-12
        assert 0<rule(v,u,.2,110.,law)["gain"]<1


if __name__=="__main__":
    pressure()
    periodic()
    print("ramp, steady, causality, periodic, phase and reversal checks passed")
