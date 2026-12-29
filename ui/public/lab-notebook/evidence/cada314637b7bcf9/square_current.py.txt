"""Metered discharge in an aligned array. Inputs deliberately exclude measured flow."""
import json
from math import sqrt

import numpy as np

from vegetation_balance import G,layers
from marsh import HERE,sha,save

INPUT=HERE/"vegetation-controls.json"


def native(h,slope,n,drag):
    u=sqrt(G*abs(slope)/(G*n*n/h**(4/3)+drag))
    return -u if slope<0 else u


def prediction(g,h,slope):
    p,w,b,k,ks=(g[x] for x in ("spacing","width","side","emergent_height","grass"))
    count=1/p**2
    m=min(k,h)
    partial=m/h
    n=sqrt(ks**(1/3)/(64*G))
    cd=1.9
    out={"n"+str(name):native(h,slope,name,0.) for name in (.012,.035,.050)}
    for key,d in (("round",1.),("square",cd),("blocked",cd*(1+.5*cd*b/p)**2),
                  ("gap",cd/(1-b/p)**2)):
        a=.5*d*count*b
        out[key+"_native"]=native(h,slope,n,a)
        laws=layers(h,slope,w,count,b,k,d,ks)
        for k1 in ("single","log","weighted","huthoff"):
            out[key+"_"+k1]=laws[k1]
        if key!="square":continue
        # Only framework in which U denotes fluid speed. Lower layer
        # fluid area phi excludes solid stems. The mean pressure force
        # on the fluid includes the full unblocked upper layer.
        phi=1-(b/p)**2
        available=(1-partial)+phi*partial
        out["fluid_native"]=native(h,slope*available,n,a)*available
        out["fluid_single"]=available*sqrt(available)*laws["single"]
        upper=layers(m,slope,w,count,b,k,d,ks)["single"]
        gap=p-b
        if partial<1:
            upper*=((h-m)/gap)**((2/3)*(1-partial**5))
        # The Huthoff upper reference is the fully emergent velocity
        # at stem height, before the exposed gap-height power.
        out["fluid_huthoff"]=(partial*phi*sqrt(available)*laws["single"]
                 +(1-partial)*sqrt(phi)*upper)
    return {k:v*w*h*1000 for k,v in out.items()}


def controls(g):
    k=g["emergent_height"]
    x=prediction(g,k,.001)
    y=prediction(g,k,-.001)
    z=prediction(g,k*(1+1.e-8),.001)
    q=prediction(g,k,0.)
    for key in x:
        assert x[key]>0 and x[key]==-y[key] and q[key]==0
        assert abs(z[key]/x[key]-1)<1.e-6
    for name in ("round","square","blocked","gap"):
        for trial in ("single","log","weighted","huthoff"):
            np.testing.assert_allclose(x[name+"_native"],x[name+"_"+trial],atol=1.e-10)
    np.testing.assert_allclose(x["fluid_native"],x["fluid_single"])
    np.testing.assert_allclose(x["fluid_native"],x["fluid_huthoff"])
    y0=native(k,.001,.025,0.)
    np.testing.assert_allclose(y0,k**(2/3)*sqrt(.001)/.025)
    return dict(above_height_limit=max(abs(z[j]/v-1) for j,v in x.items()),
                zero=max(abs(v) for v in q.values()),sign_symmetry=True,empty_native=True)


def score(v,obs,tol):
    err=np.asarray(v)-obs
    return dict(discharge=v,error=err.tolist(),absolute=np.abs(err).tolist(),bias=err.mean(),
                rmse=np.sqrt(np.mean(err**2)),mean_relative=np.mean(np.abs(err)/obs),
                worst_relative=np.max(np.abs(err)/obs),within=int((np.abs(err)<=tol).sum()))


def source(data,nominal):
    g=data["geometry"]
    trials=data["cases"]
    states=list(trials.values())
    q=np.array([r["q"] for r in states])*1000
    uncertainty=np.array([r["uncertainty_q"] for r in states])*1000
    if nominal:
        forcing=[(r["reference_h"],g["bed_slope"]) for r in states]
    else:
        forcing=[(r["interior_mean_mm"]*.001,r["interior_water_slope"]) for r in states]
    assert min(s for h,s in forcing)>0
    responses=[prediction(g,h,s) for h,s in forcing]
    scored={k:score([v[k] for v in responses],q,uncertainty) for k in responses[0]}
    ref=min(scored[k]["rmse"] for k in ("square_native","n0.012","n0.035","n0.05"))
    for v in scored.values():
        v["admit"]=bool(v["worst_relative"]<.15 and v["within"]>=3 and v["rmse"]<ref)
    return dict(forcing=forcing,states=list(trials),litres_per_second=q.tolist(),
        intervals=uncertainty.tolist(),best_control=ref,results=scored)


def main():
    data=json.loads(INPUT.read_bytes())["square"]
    tests=controls(data["geometry"])
    measured=source(data,False)
    published=source(data,True)
    eligible=[k for k,x in measured["results"].items() if x["admit"] and published["results"][k]["admit"]]
    save("square-current.json",dict(input=sha(INPUT),code=sha(HERE/"vegetation_balance.py"),
            controls=tests,measured=measured,published=published,cleared=eligible))
    for v in ("square_native","square_single","square_huthoff","blocked_native","fluid_huthoff","gap_native"):
        print(v,*[round(x["results"][v]["rmse"],3) for x in (measured,published)])
    print("Eligible",eligible)


if __name__=="__main__":main()
