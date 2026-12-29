"""Transfer new shear responses to earlier instruments without changing the mean tide."""
from contextlib import chdir
import ctypes as ct
import json
from pathlib import Path
import numpy as np
import pandas as pd
import column
from vector import prediction
from ranking import velocity, valid, launches, best, strength, code, events
from comparison import ranks, comparisons
from issue import samples, stamp, sealed
from seal import profile

ROOT=Path.cwd()
MDR=(ROOT/"../modal-return").resolve()
lib=ct.CDLL(str(ROOT/"lag41.so"))
arr=np.ctypeslib.ndpointer(dtype=np.float64,flags="C_CONTIGUOUS")
lib.solve.argtypes=[ct.c_size_t,ct.c_double,ct.c_double,arr,arr,arr]
lib.solve.restype=ct.c_int


def process(u,scale):
    a=np.empty((len(u),5,2))
    audit=np.zeros(1)
    assert lib.solve(len(u),column.PERIOD/16,scale,np.ascontiguousarray(u),a,audit)==0
    d=column.delays(u)
    delta=np.max(abs(d["speed"]-a[:,4]))
    assert delta<1.e-10
    for i,k in enumerate(["distance","travel","energy","cubic"]):
        d[k]=a[:,i]
    return d,audit[0],delta


def series():
    with chdir(MDR):
        for group,site,month,step,s,t,x,at,y,_ in launches():
            yield group,site,month,step,s,t,x,at,y,None
    proof=json.loads(Path("predictions.json").read_bytes())
    passed=set(pd.read_csv("coverage.csv").query('status=="scored"').site)
    for m in json.loads(Path("histories.json").read_bytes()):
        site=m["site"]
        if site in passed:
            h,a=samples(m,False),samples(m,True)
            yield ("new_bay" if site.startswith("SFB") else "new_external",site,
                   m["issue"][:10],6,stamp(m["start"])+28*1440,h[0],profile(h,"primary"),a[0],
                   profile(a,"primary"),sealed(site,"primary",proof))


def call(meta,step,s,t,x,at,y,p,save):
    train=t<s-7*1440
    ok=valid(x)
    if min((train&ok).sum()/21,(~train&ok).sum()/7)<.8*1440/step:
        return
    n=len(p["joint"][::step])
    i=(at-s)//step
    use=valid(y)&(np.bincount(i,minlength=n)[i]==1)
    if use.sum()<.8*n:
        return
    z=strength(p["interact"][::step,:,0])
    past=np.vstack([z[:1],z[:-1]])
    future=np.vstack([z[1:],z[-1:]])
    other=np.maximum(past,future)
    other[0]=z[1]
    other[-1]=z[-2]
    for cm in [1,2,4]:
        base=code(p["joint"][::step,:,0],cm/100)
        budget=(base!=0).sum()
        observed=code(y[:,:,0],cm/100)
        pair=use[1:]&use[:-1]&(np.diff(at)==step)&(observed[1:]==observed[:-1])
        keep=np.r_[pair,False]|np.r_[False,pair]
        for name,score in dict(joint=None,margin=z,minimum=np.minimum(z,other),average=.5*(z+other)).items():
            q=base if name=="joint" else best(score,budget,False)
            pred=q[i[use]]
            assert (q!=0).sum()==budget
            for tag,a in [("single",observed),("adjacent",np.where(keep,observed,0))]:
                save.append(dict(**meta,definition=tag,method=name,cm=cm,issued=budget,
                                 retained=(pred!=0).sum(),n=use.sum(),**events(a[use],pred)))


def main():
    t0=np.arange(5000)*.03
    u=np.stack([np.cos(t0),np.sin(t0)],1)
    d,_,_=process(u,1.)
    test=max(abs(d["distance"]-d["speed"]).max(),abs(d["travel"]-d["carry"]).max())
    assert test<1.e-10
    print("constant-speed recovery",test)
    controls=pd.read_csv(MDR/"hybrid.csv").query('method=="interact"')
    controls2=pd.read_csv("trial.csv").query('view=="primary" and method=="interact"')
    results=([],[],[])
    rows=[]
    checks=[]
    for group,site,month,step,s,t,x,at,y,frozen in series():
        meta=dict(dataset=group,site=site,month=month,campaign=month if group=="usgs" else site[:5])
        assert t[-1]<s and at.min()>=s and at.max()<s+14*1440
        minutes=np.arange(s-30*1440,s+14*1440)
        ii=t-minutes[0]
        assert ii.min()>=0
        good=valid(x)
        fit=column.tide(t,x,minutes)
        mean=fit.mean(1)
        scale=column.norm(mean[ii][good]).mean()
        a,r,delta=process(mean,scale)
        extra=column.correct(a,ii,column.half(x-fit[ii]),good)
        p,_=prediction(t,x,s+np.arange(14*1440),["joint","interact"])
        call(meta,step,s,t,x,at,y,p,rows)
        ref=p["interact"]
        f=len(ref)
        assert np.max(abs(ref-fit[-f:]))<1.e-10
        p={"interact":ref}
        for name,z in extra.items():
            p[name]=ref+np.stack([z[-f:],-z[-f:]],axis=1)
        error=max(abs(v.mean(1)-ref.mean(1)).max() for v in p.values())
        assert error<1.e-12
        match=max(abs(v-frozen[k]).max() for k,v in p.items() if k in frozen) if frozen else np.nan
        assert frozen is None or match<1.e-10
        checks.append(dict(**meta,scale=scale,constant=test,cubic=r,speed=delta,mean=error,frozen=match))
        velocity(meta,step,s,at,y,{k:v[at-s] for k,v in p.items()},results)
        if len(checks)%10==0:
            print(len(checks),flush=True)
    assert len(checks)==80
    metrics,days,signs=map(pd.DataFrame,results)
    c=pd.concat([controls,controls2]).set_index(["site","month"])
    m=metrics.query('method=="interact"').set_index(["site","month"]).loc[c.index]
    for field in ["samples","rmse","vector","shear","signed_hits","signed_false"]:
        np.testing.assert_allclose(c[field],m[field],atol=1.e-10,rtol=1.e-10)
    aliases=pd.DataFrame(rows)
    summary=pd.concat([ranks(q).assign(definition=k) for k,q in aliases.groupby("definition")])
    fields=["rmse","vector","first5","first5_vector","final","final_vector","shear"]
    agg=comparisons(metrics,"interact",fields)
    for file,d in zip(("audit","errors","days","signs","warnings","ranking","omissions"),
                      (pd.DataFrame(checks),metrics,days,signs,aliases,summary,agg)):
        d.to_csv("carry-"+file+".csv",index=False,float_format="%.12g")


if __name__=="__main__":
    main()
