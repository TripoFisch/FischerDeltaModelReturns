"""A common physical step across the network with unchanged operating cadence."""
from dataclasses import replace
import json
from math import fsum
import sys
from unittest.mock import patch

import numpy as np
import chadbourne_identify as ci
from marsh import MC,HERE,sha,save

OPTIONS={"a2":(2,False),"a2t":(2,True),"a4":(4,False),"a4t":(4,True)}


def series(x,n):
    v=np.asarray(x,dtype=float)
    a=np.r_[v[0],v[:-1]]
    out=np.empty((len(v),n))
    for j in range(n-1):out[:,j]=a+((j+1.)/n)*(v-a)
    out[:,-1]=v
    return out.ravel()


def expanded(h,n):
    return replace(h,steps=h.steps*n,dt=h.dt/n,
         stage=[(i,series(v,n)) for i,v in h.stage],
         inflow=[(i,series(v,n)) for i,v in h.inflow],
         params=[(i,j,series(v,n)) for i,j,v in h.params])


def interp(a,b,f):
    if f==1. or a is None:return b
    assert len(a)==len(b)
    result=[]
    for x,y in zip(a,b):
        assert x[:-1]==y[:-1]
        result.append((*y[:-1],x[-1]+f*(y[-1]-x[-1])))
    return result


class Equal:
    """Advance the same native state multiple times per operation decision."""
    def __init__(self,source,dt,n):
        self.child=source
        self.base=dt
        self.n=n
        self.last_params=None
        self.last_dc=None
        self.host=0
        self.more=[]
        self.history=[]

    def __getattr__(self,name):
        return getattr(self.child,name)

    def step(self,params,inflow):
        rows=[]
        self.host+=1
        for j in range(self.n):
            f=(j+1.)/self.n
            p=interp(self.last_params,params,f)
            dc=interp(self.last_dc,inflow,f)
            parts=self.child.step(p,dc)
            if parts==1:
                rows.append((self.base/self.n,np.asarray(self.child.end_flows()),
                             np.asarray(self.child.elements())))
            else:
                extra=self.child.flow_parts()
                assert len(extra)==parts
                rows.extend((dt,np.asarray(q),np.asarray(e)) for dt,q,e in extra)
        self.last_params,self.last_dc=list(params),list(inflow)
        assert fsum(r[0] for r in rows)==self.base
        if len(rows)!=self.n:self.more.append([self.host,[r[0] for r in rows]])
        self.history=rows
        return len(rows)

    def flow_parts(self):
        return self.history


def run(c,arm):
    n,split=OPTIONS[arm]
    original=ci.operate.solver
    trace={}
    def stepped(net,h,specs,*args,**kw):
        finer=expanded(h,n)
        native=original(net,finer,specs,*args,**kw)
        assert h.dt==300 and h.theta==.6
        for (_,prior),(_,more) in zip(h.stage,finer.stage):
            np.testing.assert_array_equal(prior,more[n-1::n])
        proxy=Equal(native,h.dt,n)
        trace["live"]=proxy
        return proxy

    with (patch.dict(ci.ARMS,{arm:(ci.F if split else None,1.e-4)}),
        patch.dict(ci.REFS,{1.e-4:"a"+str(n)}),
        patch.object(ci.operate,"solver",stepped)):
        ci.full(c,arm)
    path=HERE/(c+"-"+arm+"-trace.json")
    data=json.loads(path.read_bytes())
    proxy=trace["live"]
    assert proxy.host==data["last"]==len(data["subdivided"])
    data.update(controls_every_s=300,step_s=300/n,additional=proxy.more,
                host_count=proxy.host,segments=sum(v for i,v in data["subdivided"]))
    data["subdivided"]=[row for row in data["subdivided"] if row[1]>n]
    save(path.name,data)
    print(c,arm,len(proxy.more),data["ec_peak"],data["level_peak"],data["valid"])


def check():
    import fdmr_py
    from fdmr_plugins.transport.state import _part_weights
    # A two-node known geometry, the same public synthetic channel
    # for stage/flux forcing and interpolated control input.
    steps=96
    dt=300
    theta=.6
    t=np.arange(1,steps+1)
    level=.25*np.sin(2*np.pi*t/72.)
    prescribed=8+3*np.cos(2*np.pi*t/72.)
    control=-.5*(t%31<7)
    channel=(0,1,1300.,.035,[([-1.5,2.],[30.,30.],[30.,37.])]*2)
    def solver(m,force):
        return fdmr_py.SaintVenant(2,[channel],[],[],[],([0.,0.],[([0.,0.],[10.,10.])],[]),
            dt/m,steps*m,theta,1.e-8,[(1,series(level,m))],[(0,force)],[])
    result={}
    for n in (2,4):
        a=Equal(solver(n,series(prescribed,n)),dt,n)
        b=solver(n,series(prescribed+control,n))
        peak=0.
        acc=0.
        flow_error=0.
        for i in range(steps):
            old=np.asarray(a.end_flows())
            stored=a.points()[-1]
            r=a.step([],[(0,control[i])])
            assert r==n
            for j in range(n):b.step([],[])
            peak=max(peak,max(abs(np.asarray(a.points())-np.asarray(b.points()))))
            left,q,_,weight,_=_part_weights(a.flow_parts(),dt,theta)
            weighted=q+left*old
            acc=max(acc,abs(dt*(weighted[0]-weighted[1])-(a.points()[-1]-stored)))
            v=prescribed+control
            expected=v[max(0,i-1)]*(1.-weight)+weight*v[i]
            if i==0:
                # Initial hydraulic discharge is prescribed independently
                # from the first withdrawal. Its old-side weight is left.
                first_residual=weighted[0]-expected
                expected+=left*(old[0]-v[0])
            flow_error=max(flow_error,abs(expected-weighted[0]))
        assert peak<1.e-8 and acc<1.e-6 and flow_error<1.e-8
        result[n]=dict(peak=peak,closure=acc,boundary=flow_error,source_weight=weight,first_residual=first_residual)
    save("adaptive-step-clock.json",result)
    print(result)


if __name__=="__main__":
    if sys.argv[1]=="check":check()
    else:run(*sys.argv[1:])
