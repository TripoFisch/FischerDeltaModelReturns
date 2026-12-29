"""Can the original explicit scheme be destabilized by quiet deeper water?"""
import json
from math import pi,sqrt
import subprocess
import sys

import numpy as np

from wave_growth import MODES,DEPTH,E,command,local,KERNEL,WORK,VARIANTS,G,DX,sequence
from marsh import HERE,save,sha

ROOT=WORK/"remote"
STEPS=(95,100,105,110)
SPEED=(0.,.13,.20,.30)
AMPLITUDES=(1.e-9,1.e-8,1.e-6)


def directory(k):
    assert k in VARIANTS
    f=ROOT/k
    assert f.resolve().is_relative_to(WORK.resolve())
    return f


def build():
    expected=json.loads((HERE/"wave-growth-build.json").read_bytes())
    helper=HERE/"wave_remote.rs"
    records={}
    for kind in VARIANTS:
        root=directory(kind)
        root.mkdir(exist_ok=True,parents=True)
        src=local(kind)/KERNEL.name
        assert sha(src)==expected[kind]["kernel"]
        for file in (helper,src):(root/file.name).write_bytes(file.read_bytes())
        cmd=command(helper.name,"model")
        subprocess.run(cmd,cwd=root,check=True,timeout=240)
        records[kind]=dict(sha=sha(root/"model"),kernel=sha(src),harness=sha(helper),command=cmd)
        print(kind,records[kind]["sha"])
    save("wave-remote-build.json",records)


def linear(kind,k,l,dt,amp,s,n):
    a=np.array([k,l])*pi/n
    q=2*sqrt(G*DEPTH)*np.linalg.norm(np.sin(.5*a))/DX
    sub=sequence(dt/1000,DEPTH,max(0.,s),kind)
    z,u=1.,0.
    series=[]
    for step in range(61):
        series.append([z*z+u*u,z])
        for f in sub*q:
            u+=f*z
            z-=f*u
    return np.asarray(series),q,len(sub)


def scenarios(minimal):
    if not minimal:
        for k,l in MODES:
            for s in SPEED:
                for dt in STEPS:
                    for a in (AMPLITUDES if (k,l)==(23,23) else (E,)):
                        yield k,l,dt,a,s,24
    for n in (24,48):
        for s in (-1.,.13):
            if not minimal and n==24 and s==.13:continue
            for a in AMPLITUDES:yield n*23//24,n*23//24,100,a,s,n


def run(kind,small):
    path=directory(kind)/"model"
    proof=json.loads((HERE/"wave-remote-build.json").read_bytes())[kind]
    assert sha(path)==proof["sha"]
    tests=list(scenarios(small))
    rows="".join(" ".join(str(u) for u in vals)+"\n" for vals in tests)
    out=subprocess.run([str(path)],input=rows,text=True,capture_output=True,check=True,timeout=370)
    x=np.fromstring(out.stdout,sep=" ").reshape(len(tests),61,7)
    assert np.isfinite(x).all() and x[:,:,4].min()>=0
    ref=json.loads((HERE/("wave-growth-"+kind+".json")).read_bytes())
    prior={tuple(r["mode"])+(r["host_ms"],):r for r in ref["primary"]}
    records=[]
    for args,trace in zip(tests,x):
        k,l,dt,amp,s,n=args
        predicted,omega,b=linear(kind,*args)
        t,gain,proj,volume,low,sub,deep=trace.T
        np.testing.assert_array_equal(t,np.arange(61))
        assert abs(gain[0]-1.)<1.e-10 and abs(proj[0]-1.)<1.e-10 and max(deep)==0.
        def summary(m):
            g=gain[:m+1]
            p=predicted[:m+1,0]
            test=max(g)
            expected=max(p)
            return dict(predicted=expected,observed=test,observed_failure=test>100.,
                predicted_failure=expected>100.,relative=abs(test/expected-1),
                mode_difference=max(abs(proj[:m+1]-predicted[:m+1,1])))
        r=dict(mode=[k,l],host_ms=dt,amplitude=amp,speed=s,n=n,
            original=bool(s<0.),linear_substeps=b,actual_substeps=int(sub[-1]),
            cycles_20=summary(20),cycles_60=summary(60),minimum=min(low),water=max(volume),deep=max(deep))
        if s==0 and amp==E:
            original=prior[k,l,dt]["cycles_60"]["observed"]
            r["control_delta"]=abs(max(gain)-original)
        if (k,l)==(1,0):
            valid=np.flatnonzero(proj[1:]<=0.)
            if len(valid):
                i=valid[0]
                first=(i+proj[i]/(proj[i]-proj[i+1]))*dt/1000.
                r["period_error"]=4*first*omega/(2*pi)-1
        records.append(r)
    return records


def experiment(small=False):
    d={}
    for kind in VARIANTS:
        rows=run(kind,small)
        primary=[r for r in rows if r["mode"][0]==r["mode"][1]==r["n"]*23//24 and r["host_ms"]==100 and r["speed"]==.13]
        comparison=[r for r in rows if r["original"]]
        assert len(primary)==len(comparison)==6
        a=[r["cycles_60"] for r in rows]
        d[kind]=dict(n=len(rows),measured=sum(v["observed_failure"] for v in a),
                predicted=sum(v["predicted_failure"] for v in a),
                agreements=sum(v["observed_failure"]==v["predicted_failure"] for v in a),
                discrepancy=sum(v["relative"]>.02 for v in a),
                min_depth=min(r["minimum"] for r in rows),max_water=max(r["water"] for r in rows),
                deep=max(r["deep"] for r in rows),all_peak=max(v["observed"] for v in a),
                without_peak=max(r["cycles_60"]["observed"] for r in comparison),
                primary=[r["cycles_60"]["observed"] for r in primary],
                control_delta=max((r["control_delta"] for r in rows if "control_delta" in r),default=None),
                period=max((abs(r["period_error"]) for r in rows if "period_error" in r),default=None))
        print(kind,d[kind])
        if not small:save("wave-remote-"+kind+".json",rows)
    positive=bool(min(d["original"]["primary"])>100. and all(v["max_water"]<1.e-10 and v["deep"]==0. and
        v["without_peak"]<5. for v in d.values()) and max(d["equal"]["all_peak"],d["both"]["all_peak"])<5.)
    value=dict(results=d,positive=positive)
    if not small:save("wave-remote-checks.json",value)
    else:
        assert positive==json.loads((HERE/"wave-remote-checks.json").read_bytes())["positive"]
        save("wave-remote-repeat.json",value)


if __name__=="__main__":
    if sys.argv[1]=="build":build()
    else:experiment(sys.argv[1]=="repeat")
