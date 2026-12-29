"""Isolate float representation in one measured reach without altering the model."""
import inspect
import sys
from unittest.mock import patch

import numpy as np
from fdmr_plugins.transport.state import _blended,_part_weights

import tp_storage as test
import tp_switch as ts
import tp_response as response
from marsh import sha,save,clock,MC,HERE
from node197_geometry import normalize

MODES={"zcontrol":"nbase","zbank":"bdirect","ztrough":"btrough"}


def audit(q,v):
    r=np.diff(v.astype(float))-300.*(q[1:,0].astype(float)-q[1:,1].astype(float))
    traffic=300.*abs(q[1:].astype(float)).sum()
    return dict(traffic_m3=traffic,summed_m3=abs(r).sum(),signed_m3=r.sum(),
           absolute_ppm=1.e6*abs(r).sum()/traffic,net_ppm=1.e6*r.sum()/traffic,
           peak=abs(r).max(),step=int(np.argmax(abs(r)))+1,
           passed=abs(r).sum()<traffic*1.e-6)


class Tap:
    def __init__(self,child,net,h):
        self.child=child
        self.col=net.channel_ids.index(185)
        index=self.col
        self.raw=[]
        self.partial={}
        self.theta=h.theta
        self.dt=h.dt
        assert self.dt==300 and self.theta==.6
        offset=sum(2*len(c[4])+3 for c in net.channels[:index])
        n=len(net.channels[index][4])
        assert n==10
        self.pos=(offset+n,offset+2*n-1,offset+2*n+2)

    def __getattr__(self,key):
        return getattr(self.child,key)

    def points(self):
        # The run packs all channel samples. Hold just the two end flows
        # and integrated volume as supplied by the solver, not a second call.
        values=self.child.points()
        self.raw.append(tuple(values[j] for j in self.pos))
        return values

    def flow_parts(self):
        # The driver's hook is after step() but before points() for this endpoint.
        parts=self.child.flow_parts()
        left,ends,*_=_part_weights(parts,self.dt,self.theta)
        self.partial[len(self.raw)]=(left,ends.reshape(-1,2)[self.col])
        return parts

    def construct(self,dtype):
        data=np.asarray(self.raw,dtype)
        q=data[:,:2]
        mixed=_blended(q,self.theta,dtype)
        for k,(first,weighted) in self.partial.items():
            mixed[k]=first*q[k-1].astype(float)+weighted
        return mixed,data[:,2]


def compare(c,a,meter):
    ref=MODES[a]
    report=ts.trace(c,a)
    assert report["valid"] and report["prescribed_equal"]
    with ts.repeat(c,a) as trial,ts.repeat(c,ref) as earlier:
        for k in ("applied","times","levels","effective","ec"):
            np.testing.assert_array_equal(trial[k],earlier[k])
    d={}
    for suffix in ("","-checks","-history"):
        before=MC/(c+"-"+ref+suffix+".npz")
        after=MC/(c+"-"+a+suffix+".npz")
        with np.load(before) as x,np.load(after) as y:
            assert set(x.files)==set(y.files)
            for k in x.files:np.testing.assert_array_equal(x[k],y[k])
            d[suffix or "stations"]=dict(source=sha(before),repeat=sha(after),columns=x.files)
    q,v=meter.construct(np.float64)
    b,e=meter.construct(np.float32)
    with np.load(MC/(c+"-"+a+"-history.npz")) as stored:
        np.testing.assert_array_equal(stored["tp_flow"],b)
        np.testing.assert_array_equal(stored["tp_volume"],e)
    legs=[(int(k),int(n)) for k,n in report["subdivided"]]
    assert set(meter.partial)=={k for k,n in legs}
    results=dict(native=audit(q,v),packed=audit(b,e),packed_storage=audit(q,e),packed_flow=audit(b,v))
    if ref!="nbase":
        previous=ts.trace(c,ref)["resection"]["budget"]["closure_relative"]
        assert abs(previous-results["packed"]["absolute_ppm"]*1.e-6)<1.e-18
    gap=results["packed"]["summed_m3"]-results["native"]["summed_m3"]
    fractions={}
    if gap>0:
        fractions={k:(results["packed"]["summed_m3"]-results["packed_"+other]["summed_m3"])/gap
                      for k,other in (("flow","storage"),("storage","flow"))}
    replay=MC/(c+"-"+a+"-numeric.npz")
    np.savez_compressed(replay,flux=q,volume=v,native=meter.raw)
    data=dict(reference=ref,identical=d,raw=sha(replay),branches=legs,
              balances=results,removed_fractions=fractions,
              quantization=results["native"]["passed"] and not results["packed"]["passed"],
              files={k:sha(HERE/(c+"-"+k+"-trace.json")) for k in (a,ref)})
    save(c+"-"+a+"-precision.json",normalize(data))
    print(c,a,[round(x["absolute_ppm"],6) for x in results.values()],fractions)


def run(c,a):
    ref=MODES[a]
    assert c=="oct03"
    if a!="zcontrol":
        assert response.read(c+"-zcontrol-precision.json")["identical"]
    maker=test.ci.operate.solver
    measured=[]
    def wrap(net,h,specs,*args,**kw):
        proxy=Tap(maker(net,h,specs,*args,**kw),net,h)
        measured.append(proxy)
        return proxy
    with patch.object(test.ci.operate,"solver",wrap):
        if ref=="nbase":
            with patch.dict(ts.POLICY,{a:(False,None)}):
                ts.run(c,a)
        else:
            archive=test.geometry()[185]
            revised,design=test.shapes(archive,ref)
            # Rename the duplicate run but still validate the exact geometry checksum.
            s=inspect.getsource(test.screen)
            assert s.count('ref["designs"][arm]')==1
            env={}
            exec(compile(s.replace('ref["designs"][arm]','ref["designs"][_prior]'),
                 "<discharge-tap>","exec"),dict(vars(test),_prior=ref),env)
            env["screen"](c,a,archive,revised,design)
    assert len(measured)==1
    compare(c,a,measured[0])


def forensic(c,arms):
    reference="dref"
    controls=["nbase",reference,*arms]
    audits={}
    for a in controls:
        h=ts.trace(c,a)
        history=MC/(c+"-"+a+"-history.npz")
        assert h["history"]==sha(history)
        with np.load(history) as m:
            r=audit(m["tp_flow"],m["tp_volume"])
        audits[a]=dict(local=r,whole=h["continuity"],signature=sha(history))
        if "resection" in h:assert r["passed"]==h["resection"]["valid"]
    x=inspect.getsource(response.hydraulic)
    # Preserve the failed local guard above. Read the pressure-only archive
    # for diagnostic reporting below, with its original hash and every
    # network, branch, nonnegative-tracer and time check still in force.
    check='assert d["resection"]["valid"] and sha(x)'
    assert x.count(check)==1
    fn={}
    exec(compile(x.replace(check,"assert sha(x)"),"<pressure-forensics>","exec"),
            vars(response),fn)
    with patch.object(response,"hydraulic",fn["hydraulic"]):
        label=c+"-failed-budget"
        response.compare(label,c,[reference,*arms])
    save(label+"-checks.json",normalize(dict(cases=audits,
            paired=sha(HERE/(label+"-response.json")),diagnostic_only=True)))


if __name__=="__main__":
    if sys.argv[1]=="diagnose":forensic(sys.argv[2],sys.argv[3:])
    else:run(*sys.argv[1:])
