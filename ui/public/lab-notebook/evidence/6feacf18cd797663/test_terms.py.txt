"""Check error orthogonality, sign of a delayed tide and support at a missing day."""
import numpy as np
from pressure_terms import resolve, TIDE, recent


def main():
    t = np.arange(1344)*900.
    keep = np.arange(len(t))%11 != 0
    t = t[keep]
    signal = np.cos(2.*np.pi*t/(3600*TIDE))
    trial = np.cos(2.*np.pi*(t-2.*3600)/(3600*TIDE))+3.
    flow = resolve(t,signal,trial,False)
    stage = resolve(t,signal,trial,True)
    assert flow["mean_sse"]>0 and abs(stage["mean_sse"])<1.e-20
    assert flow["daily_sse"]<1.e-18 and flow["remainder_sse"]<1.e-18
    assert abs(flow["model_late_hours"]-2.)<1.e-9
    sample = np.ones((120,4))
    include = np.ones(120,dtype=bool)
    include[:6] = False
    output = recent(sample,include)
    assert np.isnan(output[0]).all() and np.all(output[1:]==1.)


if __name__=="__main__":
    main()
