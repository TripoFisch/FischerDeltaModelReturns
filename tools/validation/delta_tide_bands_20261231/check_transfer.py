"""Synthetic independent checks of the tidal operator and its fallbacks."""
from __future__ import annotations

import numpy as np

from tide_transfer import ARMS, BUFFER, HORIZON, WEEK, compare, components, estimate


def checks():
    t = np.arange(-WEEK-BUFFER,HORIZON+BUFFER+1)/4.
    a = np.cos(t*2*np.pi/24.)
    b = 1.3*np.sin(t*2*np.pi/12.)
    wave = a+b
    x,spread = components(wave)
    np.testing.assert_allclose(x["bands"][:,0],a[BUFFER:-BUFFER],atol=2.e-12,rtol=0)
    np.testing.assert_allclose(x["bands"][:,2],b[BUFFER:-BUFFER],atol=2.e-12,rtol=0)
    y = wave[BUFFER:BUFFER+WEEK+1].copy()+.2
    for name in ARMS:
        data = x[name]
        w = np.linspace(.02,.04,data.shape[1])
        test = data @ w
        result,meta = estimate(data, test[:WEEK+1],spread)
        assert meta["status"]=="ok"
        np.testing.assert_allclose(np.diff(result),np.diff(test[WEEK:]),rtol=0,atol=1.e-12)
        assert estimate(data,test[:WEEK+1]*100,spread)[0] is None
        assert estimate(data,test[:WEEK+1]*np.nan,spread)[0] is None
    absent = np.zeros_like(wave)
    assert components(absent)[0] is None
    assert estimate(np.ones((len(wave),1)),y,spread)[0] is None
    reference,_ = compare(y,wave,False)
    fixed,_ = compare(y+3.,wave+1.5,False)
    for tag in reference:
        np.testing.assert_allclose(fixed[tag]-3.,reference[tag],atol=1.e-10,rtol=0)
    y[::4]=np.nan
    y[-1]=wave[BUFFER+WEEK]+.2
    recovered,meta = compare(y,wave,False)
    for tag in ARMS:
        assert recovered[tag] is recovered["tide"] and meta["fits"][tag]["status"]=="past pairs"
    print("harmonics, signed datum, three recoveries, rank, amplitude and fallback checks passed")


if __name__=="__main__":
    checks()
