"""Compare predicted mode growth to a closed nonlinear basin, independent intervals."""
import json
from math import pi,sqrt
import subprocess
import sys

import numpy as np

from sill_acoustic import local,WORK,KERNEL
from sill_modes import VARIANTS,sequence,G,DX
from sill_pressure import FLOW
from marsh import HERE,save,sha

N=24
MODES=((23,23),(23,0),(1,0),(12,12),(3,2))
STEPS=range(50,201,5)
DEPTH=FLOW["1"][1]
ROOT=WORK/"standing"
E=1.e-8


def directory(k):
    f=ROOT/k
    assert f.resolve().is_relative_to(WORK.resolve())
    return f


def command(input,name):
    return ["rustc","--edition=2024","-C","opt-level=3",input,"-o",name]


def build():
    checks=json.loads((HERE/"sill-acoustic-build.json").read_bytes())
    helper=HERE/"wave_growth.rs"
    records={}
    for kind in VARIANTS:
        root=directory(kind)
        root.mkdir(exist_ok=True,parents=True)
        src=local(kind)/KERNEL.name
        assert sha(src)==checks[kind].get("kernel",checks[kind].get("source"))
        for file in (helper,src):(root/file.name).write_bytes(file.read_bytes())
        cmd=command(helper.name,"model")
        subprocess.run(cmd,cwd=root,check=True,timeout=120)
        records[kind]=dict(sha=sha(root/"model"),kernel=sha(src),harness=sha(helper),command=cmd)
        if kind in ("original","equal"):
            cmd=command(helper.name,"existing")
            cmd.insert(1,"--test")
            subprocess.run(cmd,cwd=root,check=True,timeout=120)
            r=subprocess.run([str(root/"existing"),"--test-threads=1"],cwd=root,timeout=120,capture_output=True,text=True)
            records[kind].update(test_command=cmd,status=r.returncode,tests=r.stdout.splitlines(),errors=r.stderr.splitlines()[:20])
            print(kind,"tests",r.returncode)
    save("wave-growth-build.json",records)


def linear(k,l,dt,kind):
    a=np.array([k,l])*pi/N
    q=2*sqrt(G*DEPTH)*np.linalg.norm(np.sin(.5*a))/DX
    dt0=dt/1000
    sub=sequence(dt0,DEPTH,0.,kind)
    z,u=1.,0.
    series=[]
    for step in range(61):
        series.append([z*z+u*u,z])
        for f in sub*q:
            u+=f*z
            z-=f*u
    return np.asarray(series),q,len(sub)


def aggregate(case,kind,trace):
    k,l,dt,amp=case
    stable,omega,n=linear(k,l,dt,kind)
    t,gain,proj,volume,minimum,sub=trace.T
    np.testing.assert_array_equal(t,np.arange(61))
    assert np.isfinite(trace).all() and abs(gain[0]-1.)<1e-12 and abs(proj[0]-1.)<1e-12
    def summary(n):
        a=stable[:n+1,0]
        b=gain[:n+1]
        return dict(predicted=max(a),observed=max(b),predicted_failure=max(a)>100,
                observed_failure=max(b)>100,max_mode_delta=max(abs(stable[:n+1,1]-proj[:n+1])))
    # Interpolate first level sign crossing as a quarter-cycle estimate.
    # This is only meaningful on the longest wave, initially at rest.
    period=None
    if (k,l)==(1,0):
        valid=np.flatnonzero(proj[1:]<=0.)
        if len(valid):
            i=valid[0]
            first=(i+proj[i]/(proj[i]-proj[i+1]))*dt/1000.
            period=4*first*omega/(2*pi)-1
    return dict(mode=[k,l],host_ms=dt,amplitude=amp,frequency_rad_s=omega,linear_parts=n,
           cycles_20=summary(20),cycles_60=summary(60),water=max(volume),minimum=min(minimum),
           total_steps=int(sub[-1]),period_ratio_error=period)


def run(kind,choices):
    root=directory(kind)
    data=json.loads((HERE/"wave-growth-build.json").read_bytes())[kind]
    assert sha(root/"model")==data["sha"] and sha(HERE/"wave_growth.rs")==data["harness"]
    inputs="".join(" ".join(map(str,c))+"\n" for c in choices)
    p=subprocess.run([str(root/"model")],input=inputs,text=True,cwd=root,check=True,
                    capture_output=True,timeout=160)
    raw=np.fromstring(p.stdout,sep=" ").reshape(len(choices),61,6)
    rows=[aggregate(c,kind,r) for c,r in zip(choices,raw,strict=True)]
    return rows,raw


def evaluate():
    cases=[(k,l,dt,E) for k,l in MODES for dt in STEPS]
    result={}
    extra=[]
    originals={}
    for kind in VARIANTS:
        rows,data=run(kind,cases)
        originals[kind]=(rows,data)
        for k,l in MODES:
            for u in (c for c in rows if c["mode"]==[k,l] and c["cycles_60"]["observed_failure"]):
                dt=u["host_ms"]
                other=[c["host_ms"] for c in rows if c["mode"]==[k,l] and not c["cycles_60"]["observed_failure"]]
                earlier=[x for x in other if x<dt]
                later=[x for x in other if x>dt]
                expanded=[dt]+([max(earlier)] if earlier else [])+([min(later)] if later else [])
                for x in expanded:
                    for e in (1.e-9,1.e-6):extra.append((k,l,x,e))
    extra=sorted(set(extra))
    for kind in VARIANTS:
        rows,data=originals[kind]
        extra_rows,trace=(run(kind,extra) if extra else ([],np.empty((0,61,6))))
        np.savez_compressed(directory(kind)/"traces.npz",main=data,more=trace)
        observations=[v["cycles_60"] for v in rows]
        stable=[v for v in rows if not v["cycles_60"]["predicted_failure"]]
        peak=max(rows,key=lambda v:v["cycles_60"]["observed"])
        alternatives=[r for r in extra_rows if r["mode"]==peak["mode"] and r["host_ms"]==peak["host_ms"]]
        result[kind]=dict(count=len(rows),additional=len(extra_rows),peak=peak,
             predicted=sum(x["predicted_failure"] for x in observations),
             failed=sum(x["observed_failure"] for x in observations),
             agreements=sum(x["observed_failure"]==x["predicted_failure"] for x in observations),
             all_early=max(x["cycles_20"]["max_mode_delta"] for x in rows),
             matched_extra=alternatives,
             stable_peak=max(v["cycles_60"]["observed"] for v in stable),
             min_depth=min(v["minimum"] for v in rows+extra_rows),
             closure=max(v["water"] for v in rows+extra_rows),
             all_peak=max(v["cycles_60"]["observed"] for v in rows+extra_rows),
             maximum_period_error=max(abs(v["period_ratio_error"]) for v in rows if v["period_ratio_error"] is not None))
        print(kind,len(rows),len(extra_rows),result[kind]["failed"],result[kind]["agreements"],peak,flush=True)
        save("wave-growth-"+kind+".json",dict(primary=rows,challenge=extra_rows))
    lookup={}
    for k in VARIANTS:
        v=result[k]
        lookup[k]=dict(water_ok=v["closure"]<1.e-10 and v["min_depth"]>=0,
                       bounded=v["all_peak"]<5)
    verified={k:bool(x["peak"]["cycles_60"]["observed_failure"] and len(x["matched_extra"])==2
                 and all(v["cycles_60"]["observed_failure"] for v in x["matched_extra"])) for k,x in result.items()}
    save("wave-growth-checks.json",dict(summaries=result,controls=lookup,amplitude=verified))


if __name__=="__main__":
    if sys.argv[1]=="build":build()
    else:evaluate()
