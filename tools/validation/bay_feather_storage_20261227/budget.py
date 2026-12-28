"""Independent two-branch storage and arrival test with signed water inputs."""
import json
from pathlib import Path
import numpy as np
from scipy.integrate import solve_ivp

from routing import HERE, reservoir, n, fixed


def independent(t,q,ks):
    """Integrate both branches as one coupled system, with explicit external volume."""
    rates=np.asarray(ks)
    records=[np.zeros(6)]
    for i,(a,b) in enumerate(zip(t[:-1],t[1:],strict=True)):
        def rhs(time,y):
            x,z=q[i]+(q[i+1]-q[i])*((time-a)/(b-a))
            u,v,shared,end=y[:4]
            return np.r_[np.array([x-u,z-v,u+v-shared,shared-end])/rates,x+z,end]
        result=solve_ivp(rhs,(a,b),records[-1],method="DOP853",atol=1e-12,rtol=1e-12)
        assert result.success
        records.append(result.y[:,-1])
    return np.asarray(records)


def trial(step,constants):
    t=np.arange(0,64*3600+step,step)
    q=np.column_stack([np.interp(t,[0,1800,5400,9000,64*3600],[0,0,6,0,0]),
                       np.interp(t,[0,3600,6300,9000,64*3600],[0,0,-3,0,0])])
    paths=[[k,*constants[2:]] for k in constants[:2]]
    pairs=[]
    interval=0.
    for i,ks in enumerate(paths):
        states,detail=reservoir.cascade(t,np.c_[q[:,i],np.zeros((len(t),2))],ks,
                                        discard_time_constants=0.)
        pairs.append(states)
        interval=max(interval,detail["max_exterior_interval_conservation_error_m3"])
    joint=np.c_[pairs[0][:,0],pairs[1][:,0],pairs[0][:,1:]+pairs[1][:,1:]]
    y=independent(t,q,constants)
    error=float(np.abs(joint-y[:,:4]).max())
    assert error<1e-6
    net=(joint@np.asarray(constants))
    vin=y[:,4]
    vout=y[:,5]
    residual=vin-vout-net
    scale=float(np.abs(vin).max())
    assert abs(vin[-1]-13500.)<1e-6 and abs(net[-1])<1e-5
    assert np.max(abs(residual))<1e-8*scale
    partial=7200//step
    return dict(step=step,k_s=constants,peak_difference=error,peak_residual=float(max(abs(residual))),
                maximum_interval=interval,partial_storage=float(net[partial]),
                partial_out=float(vout[partial]),partial_in=float(vin[partial]),
                final_storage=float(net[-1]),final_out=float(vout[-1]),final_in=float(vin[-1]))


def cutoff():
    dt=900
    t=dt*np.arange(-80,50)
    history=np.c_[t,12+np.sin(t/7200.)]
    lag=[1800.,1800.,1800.]
    v,_=fixed({"x":history},0,"x",t,lag)
    assert np.isfinite(v[t>=0]).all()
    history[t>0,1]=1e8
    w,_=fixed({"x":history},0,"x",t,lag)
    np.testing.assert_array_equal(v,w)
    shaken=history[t!=-2*dt]
    gap,_=fixed({"x":shaken},0,"x",t,lag)
    assert np.isnan(gap[(t>=-2*dt)&(t<29*dt)]).all()
    assert np.isfinite(gap[t>=29*dt]).all()
    return dict(after_issue_unchanged=True,first_valid_after_gap_s=int(t[(t>=0)&np.isfinite(gap)][0]))


def evaluate():
    test=[trial(dt,ks) for dt in [300,900] for ks in ([3600.]*4,[3600.,5400.,2700.,1800.])]
    historical=json.loads((HERE/"matched.json").read_bytes())
    worst=max(v["maximum"] for v in historical["periods"].values())
    assert worst<1e-3
    return dict(trials=test,future=cutoff(),historical_maximum_m3=worst,
                hashes={p.name:n.digest(p) for p in [Path(__file__),HERE/"matched.json",HERE/"routing.py"]})
