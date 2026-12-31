"""Conservative observation operators on existing modeled states. No gauge readings."""
from pathlib import Path
import json
import sys

import numpy as np

from branch_projection import CASES,CHANNELS,DAYS,LOCATIONS,NAMES,read,weights
from common_water import STATIONS
from control import ARCHIVE,digest,origin
from fdmr_plugins.dsm2 import network
from island_control import readings
from store_capture import geometry,section

HERE = Path(__file__).resolve().parent
STUDY = HERE.parent/"steamboat_projection_20261231"
AXES = ("length","width","volume")
METHODS = (*NAMES,"weighted")
DT = 300.


def vertical(shape,z):
    bed,width,_ = (np.asarray(v,dtype=float) for v in shape)
    dz = np.diff(bed)
    assert (dz>0.).all() and (width>=0.).all() and z.min()>bed[0] and z.max()<=bed[-1]
    integral = np.r_[0.,np.cumsum(.5*(width[1:]+width[:-1])*dz)]
    j = bed.searchsorted(z)-1
    b = np.interp(z,bed,width)
    a = integral[j]+(z-bed[j])*.5*(b+width[j])
    assert np.all((a>0.) & (b>0.))
    return b,a


def integrals(values,length):
    """Return a primitive of the same local quadratic as Simpson quadrature."""
    first,middle,last = values[:,0:-1:2],values[:,1::2],values[:,2::2]
    n = first.shape[1]
    assert n>0 and middle.shape==last.shape==first.shape
    a = 2.*(last-2.*middle+first)
    b = last-first-a
    lowest = np.minimum(first,last)
    # A convex quadratic may dip below zero between positive sampling points.
    inside = (a>0.) & (b<0.) & (2.*a+b>0.)
    lowest[inside] = first[inside]-(b[inside]**2)/(4.*a[inside])
    assert lowest.min()>0.
    step = length/n
    full = np.cumsum((first+4.*middle+last)*(step/6.),axis=1)
    assert np.isfinite(full).all() and (np.diff(full,axis=1)>0.).all()

    def upstream(fraction):
        assert 0.<=fraction<=1.
        if fraction==1.:
            return full[:,-1]
        j = int(fraction*n)
        u = fraction*n-j
        val = u*(first[:,j]+u*(.5*b[:,j]+u*a[:,j]/3.))*step
        return full[:,j-1]+val if j else val

    return upstream


def wetted(stages,sections,length):
    loc = np.linspace(0.,1.,len(sections))
    levels = stages[:,0,None]*(1.-loc)+stages[:,1,None]*loc
    data = [vertical(shape,z) for shape,z in zip(sections,levels.T,strict=True)]
    width,area = (np.stack(series,axis=1) for series in zip(*data))
    return integrals(width,length),integrals(area,length)


def rms(x):
    return float(np.sqrt(np.mean(x*x)))


def operators(q,z,previous,channel,stations):
    length,shapes = channel
    assert q.shape==z.shape==previous.shape and q.shape[1]==2
    assert all(np.isfinite(a).all() for a in (q,z,previous))
    surface,now = wetted(z,shapes,length)
    _,old = wetted(previous,shapes,length)
    plan = surface(1.)
    dvol = (now(1.)-old(1.))/DT
    upstream,downstream = q.T
    residual = downstream-upstream+dvol
    error,endpoint = 0.,0.
    values = {}
    per_site = {}
    for location,x in (("u",0.),("d",1.),*stations.items()):
        linear = readings(q,z,x)
        w = surface(x)/plan
        assert np.all((w>=0.) & (w<=1.))
        local = (now(x)-old(x))/DT
        remote = ((now(1.)-now(x))-(old(1.)-old(x)))/DT
        adjusted = upstream*(1.-w)+downstream*w
        balance = upstream-local+residual*w
        if x in (0.,1.):
            # Check the mathematical result before removing roundoff at the boundary.
            actual = q[:,int(x)]
            for result in (adjusted,balance):
                endpoint = max(endpoint,float(np.max(np.abs(result-actual))))
                assert endpoint<=1.e-8
                result[:] = actual
                np.testing.assert_array_equal(result,actual)
        # Check each compartment independently, including the sign of stored water.
        checks = (upstream-balance+residual*w-local,
                  balance-downstream+residual*(1.-w)-remote,
                  upstream-adjusted-(upstream-downstream)*w,
                  adjusted-downstream-(upstream-downstream)*(1.-w))
        error = max(error,*(float(np.max(np.abs(k))) for k in checks))
        assert error<=1.e-8
        if location in stations:
            values[location] = np.stack((linear[:,0],adjusted,balance),axis=1)
            per_site[location] = dict(x=x,w_min=float(w.min()),w_max=float(w.max()),
                                      rms_width=rms(adjusted-linear[:,0]),rms_storage=rms(balance-linear[:,0]),
                                      residual_term=rms(residual*w),storage_term=rms(local))
    proof = dict(closure_max=error,endpoint_max=endpoint,exact_endpoints=True,
                 surface_min=float(plan.min()),surface_max=float(plan.max()),length=length,
                 rms_residual=rms(residual),rms_storage=rms(dvol),dominated=rms(residual)>rms(dvol),
                 rms_end_difference=rms(upstream-downstream),sites=per_site)
    return values,proof


def synthetic():
    """Widening triangular planform, level rise, flow reversal and zero discharge."""
    # Width rises from 10 m to 30 m along a 300 m reach. A uniform 0.5 m rise
    # stores 3000 m3, so a midpoint receives 3/8 of the 10 m3/s rate change.
    q = np.array([[5.,-5.],[0.,0.],[-5.,5.],[3.,3.]])
    old = np.ones_like(q)
    now = old+np.array([[.5,.5],[0.,0.],[-.5,-.5],[.5,-.5]])
    shape = [([0.,3.],[b,b],[0.,0.]) for b in (10.,20.,30.)]
    values,proof = operators(q,now,old,(300.,shape),{"m":.5})
    assert proof["exact_endpoints"]
    np.testing.assert_allclose(values["m"][:3],[[0.,1.25,1.25],[0.,0.,0.],[0.,-1.25,-1.25]],atol=1.e-13)
    # The final local volume tendency is 5/3 m3/s, the residual is -5/3.
    np.testing.assert_allclose(values["m"][-1],[3.,3.,3.-5./3.-5./8.],atol=1.e-13)
    w,a = vertical(([0.,1.,3.],[0.,2.,6.],[0.,1.,2.]),np.array([.5,1.,1.5,3.]))
    np.testing.assert_allclose(w,[1.,2.,3.,6.])
    np.testing.assert_allclose(a,[.25,1.,2.25,9.])
    f = integrals(np.array([[1.,1.25,2.,3.25,5.]]),2.)
    for x in (0.,.05,.35,.5,.9,1.):
        np.testing.assert_allclose(f(x),2.*x+(2.*x)**3/3.)

def forecast(day,method,archive,reference,raw,net,seal):
    assert method in METHODS and day in DAYS
    name = "dsm" if method=="weighted" else method
    uid = day+"-"+name
    manifest = raw/"intake"/(uid+".json")
    intake = manifest.with_suffix(".npz")
    meta = read(manifest)
    assert meta["states"]==digest(intake) and meta["day"]==day and meta["method"]==name
    assert meta["geometry"]==geometry(net) and meta["previous"]==meta["step"]==DT
    prior = archive/(uid+".npz")
    assert seal[day]["records"][name]["projection"]==digest(prior)
    profiles = weights()
    with np.load(prior,allow_pickle=False) as f:
        t = f["t"]
        stations = {k:f[k] for k in LOCATIONS}
    if method=="weighted":
        weighted = reference/(day+".npz")
        assert digest(weighted)==seal[day]["records"]["dsm"]["control"]
        with np.load(weighted,allow_pickle=False) as f:
            np.testing.assert_array_equal(f["t"],t)
            for location in LOCATIONS:
                stations[location] = f["weighted"]
    assert len(t)==meta["n"] and np.all(np.diff(t)==900)
    assert t[0]>CASES[day]["issue"] and t[-1]<=CASES[day]["last"]
    proof = {}
    fields = {k:np.repeat(v[None],len(AXES),axis=0) for k,v in stations.items()}
    with np.load(intake,allow_pickle=False) as f:
        np.testing.assert_array_equal(f["t"],t)
        for key in CHANNELS:
            j = list(STATIONS).index(key)
            q,z = f[key+"_q"],f[key+"_z"]
            if method=="weighted":
                q = .6*q+.4*f[key+"_prev"]
            previous = f[key+"_old"]
            estimates,book = operators(q,z,previous,section(net,key),{k:v[key] for k,v in profiles.items()})
            proof[key] = book
            for location,value in estimates.items():
                flow_stage = readings(q,z,profiles[location][key])
                np.testing.assert_array_equal(value[:,0],flow_stage[:,0])
                if method=="weighted":
                    # Match common_water.py's order of operations exactly. Its DSM2
                    # time sensitivity interpolated before weighting the two steps.
                    x = profiles[location][key]
                    prev = readings(f[key+"_prev"],previous,x)
                    inst = readings(f[key+"_q"],z,x)
                    expected = .6*inst[:,0]+.4*prev[:,0]
                    np.testing.assert_allclose(value[:,0],expected,rtol=0.,atol=1.e-10)
                    value[:,0] = flow_stage[:,0] = expected
                if method!="weighted" or location=="midpoint":
                    np.testing.assert_array_equal(flow_stage,stations[location][:,j])
                fields[location][:,:,j,0] = value.T
                fields[location][:,:,j,1] = flow_stage[:,1]
    for location,data in fields.items():
        if method!="weighted" or location=="midpoint":
            np.testing.assert_array_equal(data[0],stations[location])
        for axis in range(len(AXES)):
            np.testing.assert_array_equal(data[axis,:,:,1],data[0,:,:,1])
        assert np.isfinite(data).all()
    file = raw/"fields"/(day+"-"+method+".npz")
    with file.open("xb") as f:
        np.savez(f,t=t,**fields)
    return dict(template=digest(prior),intake=meta,prediction=digest(file),proof=proof)


def main(base,reference,archive,raw):
    synthetic()
    seal = read(STUDY/"receipt.json")["locks"]
    assert set(seal)==set(DAYS) and len(list((raw/"intake").glob("*.json")))==24
    clock = np.arange(6049)*300+CASES["10-18"]["last"]-6048*300
    tf = base/ARCHIVE
    net,_ = network.read(tf,origin(tf,clock),2)
    (raw/"fields").mkdir(mode=0o700)
    results = {day:{m:forecast(day,m,archive,reference,raw,net,seal) for m in METHODS} for day in DAYS}
    with (raw/"lock.json").open("x") as f:
        json.dump(results,f,indent=2,allow_nan=False)
        f.write("\n")
    print("Locked signed hydraulic operators on all approved locations, clocks and endpoints.")


if __name__=="__main__":
    main(*(Path(x) for x in sys.argv[1:]))
