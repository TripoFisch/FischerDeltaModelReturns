"""Analytical tests of volume, mass, return ordering and time since storage."""
import numpy as np

from moving_side import Side


def pulse(order):
    # Initial mass 24. Add three water units at 4 then one at 40.
    # Drain two units, then everything. All ages exclude the initial water.
    side = Side(np.array([2.,5.,6.,4.,0.]), np.array([12.]), order)
    total = 0.
    for j, (amount, concentration) in enumerate([(7.,4.), (5.,40.), (4.,2.), (4.,1.)], 1):
        v = np.array([amount])
        c = np.array([concentration])
        previous = amount*concentration+side.mass[0]
        side.move(j, v, c)
        assert abs(v[0]*c[0]+side.mass[0]-previous)<1e-11
        if j < 3:
            assert v[0]==4. and c[0]==concentration
        else:
            released=v[0]*c[0]-amount*concentration
            total+=released
            if j==3:
                expected={"mixed":76./3, "recent":44., "oldest":24.}[order]
                assert abs(released-expected)<1.e-10
    receipt=side.receipt(1,3600,0.)
    assert abs(total-76.)<1e-10
    assert abs(receipt["prior_release"]-2.)<1e-10
    expected_age={"mixed":29./12, "recent":9./4, "oldest":11./4}[order]
    assert abs(receipt["new_hours"]-expected_age)<1e-10
    print(order, "returned", total, "known age", receipt["new_hours"])


def uniform(order):
    # Fill, hold and drain repeatedly. A constant profile must remain constant
    # with unequal cell concentrations and an initially empty margin.
    t=np.arange(301)*2*np.pi/35
    rates=np.maximum(np.sin(t),0)
    values=np.array([0.,8.,15.,72.])
    side=Side(rates,values,order)
    for j in range(1,len(t)):
        m=np.full(4,4.)
        c=values.copy()
        side.move(j,m,c)
        assert np.allclose(c,values,atol=1e-11,rtol=1e-12)
        assert np.allclose(m+rates[j],4.+rates[j-1],atol=1e-11,rtol=1e-12)
    side.receipt(len(values),300,0.)


if __name__=="__main__":
    for key in ("mixed","recent","oldest"):
        pulse(key)
        uniform(key)
