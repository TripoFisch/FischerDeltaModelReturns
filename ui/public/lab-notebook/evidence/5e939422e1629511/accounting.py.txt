"""Independently check the volume represented by a translated release anomaly."""
from pathlib import Path
import json
import numpy as np

import signals
from collect import sha,HERE,MAIN,TRIB


def integrate(times,q):
    return float(np.diff(times)@((q[:-1]+q[1:])*.5))


def synthetic(step,lag,offset):
    # Independent triangular positive and negative pulses. Both return to base.
    k=np.arange(-9,3,dtype=float)*step
    pulse=np.array([0.,0.,0.,2.,4.,2.,0.,0.,0.,0.,300.,500.])
    assert lag>7*step
    a=np.column_stack([k,100+pulse])
    b=np.column_stack([k,30-.25*pulse])
    lag2=lag-.5*step
    duration=offset+lag+2*step
    times=np.unique(np.r_[0.,offset,offset+lag,offset+lag2,
                          offset+lag+k[2:7],offset+lag2+k[2:7],duration])
    times=times[times>=0.]
    def both(x):
        return signals.change(a,0,x,lag,offset)+signals.change(b,0,x,lag2,offset)
    volume=integrate(times,both(times))
    regular=np.arange(0.,duration,step)
    uniform=integrate(regular,both(regular))
    expected=.75*8*step
    if lag2<7*step:
        # In the first fixture the negative tributary pulse was already
        # under way. Its start is not zero at the chosen issue time.
        elapsed=7*step-lag2
        rise=.5*elapsed/step
        partial=expected+.5*rise*elapsed+rise*(duration-offset)
        np.testing.assert_allclose(volume,partial,rtol=1.e-9)
        return dict(step=step,lag=lag,offset=offset,integrated=volume,uniform=uniform,
                    expected=partial,terminal_flow=rise,truncated=True)
    np.testing.assert_allclose([volume,uniform],expected,rtol=1.e-9)
    np.testing.assert_array_equal(both(times)[[0,1,-1]],0.)
    # Change the final observation by a finite ramp and calculate its
    # contribution up to the lag, then measure the throughflow after arrival.
    rising=a.copy()
    rising[k==0,1]+=2.
    y=np.array([0.,offset,offset+lag-step,offset+lag,offset+lag+3*step])
    terminal=signals.change(rising,0,y,lag,offset)-signals.change(a,0,y,lag,offset)
    np.testing.assert_allclose(terminal,[0.,0.,0.,2.,2.],atol=1.e-9)
    np.testing.assert_allclose(integrate(y,terminal),7.*step,rtol=1.e-9)
    a[k>0,1]=-1.e6
    b[k>0,1]=1.e6
    np.testing.assert_allclose(integrate(times,both(times)),expected,rtol=1.e-9)
    a[:,1]=0.
    np.testing.assert_array_equal(signals.change(a,0,times,lag,offset),0.)
    a[:,1]=10.
    np.testing.assert_array_equal(signals.change(a,0,times,lag,offset),0.)
    return dict(step=step,lag=lag,offset=offset,integrated=volume,uniform=uniform,
                expected=expected,terminal_flow=2.,in_transit_change_m3=step)


def network():
    coords,shapes,records=signals.read()
    t0=signals.ORIGINS["april"][0]
    times=t0+np.arange(-300,5)*900.
    data={s:np.column_stack([times,np.full(len(times),10. if s in TRIB else 200.)]) for s in MAIN+TRIB}
    # Keep the wave clock fixed. The triangular release and side entry
    # have opposite signs, with both moving through one upstream reach.
    data[MAIN[0]][293:296,1]+=[2.,4.,2.]
    data[TRIB[0]][293:296,1]-=[.5,1.,.5]
    duration=np.arange(0.,100.,.25)
    simulated=signals.forecast(data,t0,coords,shapes,duration)
    values={}
    for k in MAIN[1:]:
        r=simulated[k]
        v=r["values"]
        amount=integrate(duration*3600.,v["relay_tributary"]-v["held"])
        main=integrate(duration*3600.,v["relay"]-v["held"])
        np.testing.assert_allclose([amount,main],[5400.,7200.],rtol=1.e-9)
        if k!=MAIN[1]:
            np.testing.assert_array_equal(v["tributary"],v["held"])
        values[k]=dict(net=amount,upstream=main,side=amount-main)
    masked={k:a[a[:,0]<=t0] for k,a in data.items()}
    for r in data.values():
        r[r[:,0]>t0,1]=1.e6
    def run(d):
        return signals.forecast(d,t0,coords,shapes,duration)[MAIN[-1]]["values"]["relay_tributary"]
    np.testing.assert_array_equal(run(masked),run(data))
    return values


def evaluate():
    missing=np.array([[-10800.,1.],[-7200.,2.],[0.,3.]])
    got=signals.change(missing,0.,np.array([0.,3600.,7200.,10800.]),10800.)
    np.testing.assert_allclose(got,[0.,1.,np.nan,2.],equal_nan=True)
    tests=[synthetic(dt,(7.25+i*.5)*dt,(.35+i)*dt) for i,dt in enumerate([300.,900.,1800.])]
    tests.append(synthetic(300.,8.25*300.,.35*300.))
    return dict(tests=tests,network=network(),gap_check=True,sha256=sha(Path(__file__)))


if __name__=="__main__":print(json.dumps(evaluate(),indent=2,allow_nan=False))
