"""Checks of the transferable bank with a nonuniform pulse and six surveys."""
from pathlib import Path
import os

import numpy as np
from transfer import select
from bank_wedge import survey, move, EXCLUDED


def pulse():
    # Simultaneous filling, drying and unchanged cells, with independent salt.
    wet=np.array([0.,2.,4.,4.,0.])
    future=np.array([3.,5.,0.,2.,0.])
    trough=np.array([7.,13.,3.,1.,6.])
    x=np.array([7.,20.,11.,19.,28.])
    bank=np.array([0.,4.,80.,4.,0.])
    v=trough+future
    v-=wet
    # Use a positive mobile volume even in the cell where the bank empties.
    v[2:4]+=7.
    totals=v+wet
    scalar=v*x+bank
    gap=move(v,x,bank,wet,future)
    assert gap<1.e-10
    np.testing.assert_allclose(v+future,totals)
    np.testing.assert_allclose(v*x+bank,scalar)
    np.testing.assert_allclose(bank,[21.,64.,0.,2.,0.])
    np.testing.assert_allclose(x,[7.,20.,(6*11+80)/10.,(6*19+2)/8.,28.])


def limits():
    xs=np.array([3.,13.,1.,0.,21.])
    bank=np.zeros(5)
    time=np.arange(610)
    volumes=np.maximum(0.,np.sin(time[:,None]*.16+np.arange(5)))
    volumes[0]=0.
    for a,b in zip(volumes[:-1],volumes[1:],strict=True):
        v=4.+b-a
        x=xs.copy()
        gap=move(v,x,bank,a,b)
        assert gap<1.e-10
        np.testing.assert_allclose(x,xs,atol=1.e-12)
        np.testing.assert_allclose(v+b,4.+b)
        np.testing.assert_allclose(bank,xs*b,atol=1.e-12)


def geometry():
    val=Path(os.environ.get("VAL",Path(__file__).resolve().parent.parent))
    for case in ("nov02","nov19","oct03","oct18","sep03","aug19"):
        f=val/"bay_reaches_20261229"/(case+"-replacement.csv")
        weak,typical,shelf=[survey(f,"banks_"+arm) for arm in ("1","2","3")]
        assert not (set(shelf)&EXCLUDED)
        assert set(weak)<=set(typical)==set(shelf)
        for uid,row in typical.items():
            assert 0<row["fraction"]<=shelf[uid]["fraction"]<=1
            if uid in weak:
                assert weak[uid]["fraction"]<=row["fraction"]
            x=row["widening"]
            # Unit high width and unit level change. Low width equals 1-x.
            total=1.-x+x/2.
            assert abs(total*row["fraction"]-x/2.)<1.e-14
        selected=select(f,f.parent/"analogue-shape.csv","transfer_1")
        allsites=select(f,f.parent/"analogue-shape.csv","transfer_2")
        assert set(selected)<=set(allsites)==set(typical)
        assert all(r["covered"]==1 and r["nsec"]>=3 for r in allsites.values())
        print(case,len(weak),len(typical),len(selected))


if __name__=="__main__":
    pulse()
    limits()
    geometry()
    print("pass simultaneous movements, local mass, uniform salt, wedge and shelf checks")
