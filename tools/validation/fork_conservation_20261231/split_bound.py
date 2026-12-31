"""A paired error bound and physical scales. Does not return an adjusted prediction."""
from pathlib import Path
import json
import sys

import numpy as np

from branch_projection import DAYS,LOCATIONS,NAMES,read,weights
from common_grade import obs
from common_water import STATIONS
from control import ARCHIVE,CASES,digest,origin
from decomposition import BASIS,TIDE,WINDOWS,check_inputs,harmonic
from fdmr_plugins.dsm2 import network
from fdmr_plugins.tidal_network import G
from fourpt import quadrature
from gate_check import write
from grade_projection import load
from mesh_geometry import REFERENCE,topology,values
from storage_flow import vertical

HERE = Path(__file__).resolve().parent
SOURCE = HERE.parent/"branch_storage_20261231"
FRAC = weights()
STEPS = ("full","week1","week2")
SITES = ("SUT","SSS")
LINK = 419


def connector(base,day):
    tf = base/ARCHIVE
    t0 = CASES[day]["last"]-6048*300
    net,run = network.read(tf,origin(tf,np.asarray([t0])),2)
    positions = [topology(net,s) for s in SITES]
    j = net.channel_ids.index(LINK)
    a,b,length,n,ends = net.channels[j]
    assert (net.node_ids[a],net.node_ids[b])==(339,340)
    assert [v["up"] for v in positions]==[339,340]
    assert all(LINK in v["adjacent"] for v in positions)
    profiles = [a for pair in zip(ends[:-1],net.midpoints[j],strict=True) for a in pair]+[ends[-1]]
    area = values(profiles,REFERENCE)[1]
    inertia = length/G*float(quadrature(len(area))@(1./area))
    arms = {}
    for node in (a,b):
        incidences = {str(net.channel_ids[i]):("out" if u==node else "in")
                      for i,(u,v,*_) in enumerate(net.channels) if u==node or v==node}
        pools = [net.pool_names[k] for k,(_,contacts,_) in enumerate(net.pools)
                 if any(e[0]==node for e in contacts)]
        gates = [str(net.gate_names[i]) for i,e in enumerate(net.links) if node in e[:2]]
        arms[str(net.node_ids[node])] = dict(channels=incidences,pools=pools,gates=gates,
                                            forcing=sum(k==node for k,_ in run.inflow),
                                            stage_boundary=sum(k==node for k,_ in run.stage))
    return profiles,dict(up=339,down=340,length_m=length,roughness=n,points=len(ends),gravity=G,
                         reference=REFERENCE,area_min=float(area.min()),area_max=float(area.max()),
                         inertia=inertia,arms=arms)


def storage(profiles,length,levels):
    # The true intermediate surface is unknown. Interpolate between nodes.
    x = np.linspace(0.,1.,len(profiles))
    surface = levels[:,0,None]*(1.-x)+levels[:,1,None]*x
    area = np.asarray([vertical(profile,z)[1] for profile,z in zip(profiles,surface.T,strict=True)])
    return (length*quadrature(len(profiles)))@area


def profile(raw,metadata,method,t,day,shapes,link):
    data = raw/"intake"/(day+"-"+method+".npz")
    check = metadata[day][method]["intake"]
    assert read(data.with_suffix(".json"))==check and digest(data)==check["states"]
    assert check["step"]==check["previous"]==300
    with np.load(data,allow_pickle=False) as f:
        np.testing.assert_array_equal(f["t"],t)
        inlets = np.column_stack([f[s+"_q"][:,0] for s in SITES])
        discharge = {s:f[s+"_q"] for s in SITES}
        stage = np.column_stack([f[s+"_z"][:,0] for s in SITES])
        previous = np.column_stack([f[s+"_old"][:,0] for s in SITES])
    tendency = (storage(shapes,link["length_m"],stage)-storage(shapes,link["length_m"],previous))/300.
    return inlets,discharge,stage[:,0]-stage[:,1],tendency


def energy(a,b):
    return float(abs(a)**2+abs(b)**2),float(.5*abs(a+b)**2),float(.5*abs(a-b)**2)


def constrain(inlets,prediction,error):
    """Compute the lower bound. Do not expose or save putative corrected rates."""
    # Positive transfer adds flow to Sutter and takes it from Steamboat.
    values = np.stack((inlets,prediction),axis=2)
    signed = values*np.array([1.,-1.])[None,:,None]
    lower = np.max(np.where(signed>=0.,-signed,-np.inf),axis=(1,2))
    upper = np.min(np.where(signed<=0.,-signed,np.inf),axis=(1,2))
    assert np.all(lower<=0.) and np.all(upper>=0.)
    reverse = ((values[:,:,0]*values[:,:,1])<=0.).any(axis=1)
    lower[reverse] = upper[reverse] = 0.
    delta = .5*(error[:,1]-error[:,0])
    bound = np.clip(delta,lower,upper)
    assert np.all(signed*(signed+bound[:,None,None])>=0.)
    remaining = np.sum(error**2,axis=1)+2.*bound*(bound-2.*delta)
    assert remaining.min()>=-1.e-8
    return remaining,int(reverse.sum()),int((bound!=delta).sum())


def pair_energy(error):
    a,b = error.T
    total = float((a@a)+(b@b))
    fixed = float(.5*((a+b)@(a+b)))
    split = float(.5*((a-b)@(a-b)))
    assert np.isclose(total,fixed+split,rtol=1.e-12,atol=1.e-9)
    return total,fixed,split


def bounds(inside,predicted,measured):
    error = predicted-measured
    total,fixed,split = pair_energy(error)
    center = error-error.mean(axis=0)
    unsteady,net,opposing = pair_energy(center)
    residual,reversed_rows,clipped = constrain(inside,predicted,error)
    bounded = float(np.sum(residual))
    assert fixed-1.e-7<=bounded<=total+1.e-7
    return dict(n=len(error),sse=total,common=fixed,difference=split,lower_bound=bounded,
                anomaly_sse=unsteady,anomaly_net=net,anomaly_split=opposing,
                blocked=reversed_rows,clipped=clipped,sut_sse=float(error[:,0]@error[:,0]),
                sss_sse=float(error[:,1]@error[:,1]))


def synthetic():
    for a,b,value in ((1.,1.,0.),(-2.,2.,1.),(0.,1.,.5)):
        t,f,g = energy(a,b)
        assert abs(t-g-f)<1.e-12 and g/t==value
        start = np.array([[10.,10.]])
        row = bounds(start,start,start-np.array([[a,b]]))
        assert row["common"]==row["lower_bound"]
    frozen = np.array([[-3.,10.]])
    row = bounds(frozen,np.array([[10.,10.]]),np.array([[5.,15.]]))
    assert row["sse"]==row["lower_bound"] and row["blocked"]==1

def periodic(clock,mask,error,signals,inertia,fit):
    data = np.column_stack([error,*signals])
    design,value,radius = harmonic(clock[mask],data[mask],clock[0],fit)
    assert design["eligible"]
    a,b,mouth,gauge,channel,branches = value
    total,net,opposing = energy(a,b)
    assert np.isclose(total,net+opposing,rtol=1.e-12,atol=1.e-9)
    amplitude = abs(a-b)*.5
    omega = 2.*np.pi/(TIDE*3600.)
    return dict(design=fit,total=total,common=net,split=opposing,share=opposing/total,
                needed_swap_m3s=float(amplitude),pair_sum_error_m3s=float(abs(a+b)),
                inertial_m=float(omega*inertia*amplitude),model_head_m=float(abs(mouth)),
                observed_contrast_m=float(abs(gauge)),link_m3s=float(abs(channel)),
                branches_m3s=float(abs(branches)),joint_m3s=float(abs(channel+branches)),
                radius_sum_m3s=float(radius[0]+radius[1]),condition=design["condition"])


def study(base,private,lab,raw,intake):
    check_inputs(raw)
    metadata = read(SOURCE/"receipt.json")
    topology_record = None
    presence,rests,tides = [],[],[]
    for day in DAYS:
        shapes,link = connector(base,day)
        if topology_record is None:
            topology_record = link
        assert link==topology_record
        t,fields = load(raw,day)
        truth,_ = obs(day,t,private,lab)
        indices = [list(STATIONS).index(k) for k in SITES]
        measured = np.column_stack([truth[s][:,0] for s in SITES])
        gauge = truth["SUT"][:,1]-truth["SSS"][:,1]
        ok = np.isfinite(np.column_stack([measured,gauge])).all(axis=1)
        n = int(ok.sum())
        eligible = bool(n>=1008 and ok[:672].any() and ok[672:].any())
        presence.append(dict(day=day,n=n,first_week=int(ok[:672].sum()),eligible=eligible))
        if not eligible:
            continue
        centered = gauge-np.mean(gauge[ok])
        for method in NAMES:
            inlet,q,head,channel = profile(intake,metadata,method,t,day,shapes,link)
            for place in LOCATIONS:
                ident = dict(day=day,method=method,position=place)
                calc = fields[method][place][:,indices,0]
                for j,s in enumerate(SITES):
                    f = FRAC[place][s]
                    np.testing.assert_array_equal(calc[:,j],q[s][:,0]*(1.-f)+q[s][:,-1]*f)
                branch = (inlet-calc).sum(axis=1)
                error = calc-measured
                for period in STEPS:
                    mask = ok.copy()
                    if period=="week1":
                        mask[672:] = False
                    elif period=="week2":
                        mask[:672] = False
                    scale = channel+branch
                    evidence = bounds(inlet[mask],calc[mask],measured[mask])
                    evidence.update(tendency_rms=float(np.mean(scale[mask]**2)**.5),
                                    pair_rms=float(np.mean(error[mask].sum(axis=1)**2)**.5))
                    rests.append(dict(**ident,period=period,**evidence))
                for basis in BASIS:
                    wave = periodic(t,ok,error,[head,centered,channel,branch],link["inertia"],basis)
                    tides.append(dict(**ident,**wave))
    return topology_record,presence,rests,tides


def summarize(rates,waves):
    data = {(r["day"],r["method"],r["position"],r["period"]):r for r in rates}
    bands = {(r["day"],r["method"],r["position"],r["design"]):r for r in waves}
    for period,group in WINDOWS.items():
        days = [d for d in group if (d,"base","midpoint","full") in data]
        if not days:
            continue
        for m in NAMES:
            for loc in LOCATIONS:
                for omit in (["all",*days] if len(days)>1 else ["all"]):
                    launches = [d for d in days if d!=omit]
                    for week in STEPS:
                        samples = [data[d,m,loc,week] for d in launches]
                        def total(k):
                            return sum(v[k] for v in samples)
                        n = total("n")
                        error = total("sse")
                        varying = total("anomaly_sse")
                        limited = total("lower_bound")
                        assert 0.<total("common")<=limited+1.e-7 and limited<=error+1.e-7
                        indices = {}
                        for basis in BASIS:
                            if week!="full":
                                indices[basis] = None
                                continue
                            harmonic_data = [bands[d,m,loc,basis] for d in launches]
                            indices[basis] = (sum(v["split"] for v in harmonic_data)/
                                              sum(v["total"] for v in harmonic_data))
                        yield dict(group=period,omitted=omit,week=week,model=m,
                                   location=loc,dates=" ".join(launches),n=n,
                                   sut=(total("sut_sse")/n)**.5,sss=(total("sss_sse")/n)**.5,
                                   rms=(error/(2.*n))**.5,best_split=(total("common")/(2.*n))**.5,
                                   bounded=(limited/(2.*n))**.5,
                                   differential=total("difference")/error,
                                   centered=total("anomaly_split")/varying,
                                   sign_limited=1.-limited/error,clipped=total("clipped"),**indices)


def conclusion(rows,rates,waves):
    answer = {}
    for m in NAMES:
        dates = sorted({r["day"] for r in rates if r["day"] in WINDOWS["later"]})
        masks = [r for r in rows if r["model"]==m and r["group"]=="later"]
        assert len(masks)==len(LOCATIONS)*len(STEPS)*(len(dates)+1 if len(dates)>1 else 1)
        tests = {k:all(r[k]>.5 for r in masks if r[k] is not None)
                 for k in ("differential","centered","sign_limited",*BASIS)}
        cases = [r for r in rates if r["day"] in dates and r["method"]==m]
        tests["every_time"] = all(min(r["difference"]/r["sse"],1.-r["lower_bound"]/r["sse"],
                                      r["anomaly_split"]/r["anomaly_sse"])>.5 for r in cases)
        tests["every_tide"] = all(r["share"]>.5 for r in waves if r["day"] in dates and r["method"]==m)
        answer[m] = dict(cases=dates,tests=tests,majority=len(dates)>1 and all(tests.values()))
    return answer


def main(base,private,lab,raw,intake,out):
    synthetic()
    topology_record,coverage,rows,waves = study(base,private,lab,raw,intake)
    summary = list(summarize(rows,waves))
    decisions = conclusion(summary,rows,waves)
    proof = dict(topology=topology_record,positions=FRAC,flow=digest(SOURCE/"receipt.json"),
                 support=coverage,decisions=decisions)
    out.mkdir(mode=0o700)
    (out/"receipt.json").write_text(json.dumps(proof,indent=2,allow_nan=False)+"\n")
    for name,records in (("bounds",rows),("tides",waves),("summary",summary)):
        write(out/(name+".csv"),records)
    print("Sealed pair diagnostics for all original positions.")


if __name__=="__main__":
    main(*(Path(a) for a in sys.argv[1:]))
