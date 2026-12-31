"""Run synthetic direction, optics, coverage and unit tests."""
import numpy as np

from optics import contrast, directions, volume, by_period


def test():
    q = np.tile([-20.,10.],672)
    v = q/200.
    seen,strong,bad = directions(q,v)
    v[1] = .07
    assert not bad.any() and strong.sum()==672
    seen,strong,bad = directions(q,v)
    assert strong.sum()==673
    v[:] = q/100.
    seen,strong,bad = directions(q,v)
    meter,reversed_flow,slack = volume("08-19","MIR",q,strong,seen,bad,
                                     {"reverse":-q,"slack":np.zeros_like(q)})
    assert meter["n"]==1344 and meter["covered"] and meter["flood_rows"]==672
    assert meter["flood_Mm3"]==672*20*900/1.e6
    assert reversed_flow["strong_missed"]==reversed_flow["false_return"]==672
    assert slack["weak_prediction"]==1344
    v[0] *= -1.
    seen,strong,bad = directions(q,v)
    assert bad.sum()==1 and not next(volume("08-19","MIR",q,strong,seen,bad,{}))["covered"]
    assert not next(volume("08-19","MIR",q[:1000],strong[:1000],seen[:1000],bad[1:1001],{}))["covered"]
    x = np.where(q<0.,13.,9.)
    y = np.full_like(q,15.)
    y[:11] = np.nan
    values = list(contrast("08-19",221,q,strong,x,y))
    assert values[0]["covered"] and not values[1]["covered"]
    assert values[0]["miner_flood_minus_ebb"]==4.
    assert values[3]["adjacent_minus_miner_flood"]==2. and values[3]["adjacent_minus_miner_ebb"]==6.
    assert not values[-1]["covered"]
    results = list(by_period(values))
    assert results[0]["blocks"]==results[0]["miner_flood_minus_ebb_positive"]==13
    assert results[1]["blocks"]==12 and results[1]["ryer_minus_miner_flood_minus_ebb"]==-4.
    print("Directional and optical screens passed.")


if __name__=="__main__":
    test()
