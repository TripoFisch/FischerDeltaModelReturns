"""Causal storage delay and a steady equivalent for a reversing shear field."""
from dataclasses import replace
from math import pi, sqrt

import numpy as np
from moving_side import Side

LAWS = ("tide", "memory", "turnover")
DELAYS = ("reach", "throat", "chain")
GROUPS = ("delay","canal","shoal","joint")
ARMS = ["control"]+[k+"_"+str(z+1) for k in GROUPS for z in range(3)]


def relax(goal, seconds, count=1):
    # Exact response to a linear change in the input over one external step.
    x = np.asarray(goal,dtype=float)
    r = 300.*count/seconds
    a = -np.expm1(-r)
    for _ in range(count):
        y = np.empty_like(x)
        y[0] = x[0]
        for j in range(1,len(x)):
            y[j] = y[j-1]+a*(x[j-1]-y[j-1])+(1-a/r)*(x[j]-x[j-1])
        x=y
    return x


def memory(velocity, seconds):
    # Repeat the prior 25 hours periodically. Only magnitude squared of each
    # mode contributes to the in-phase part of the exponential response.
    power = abs(np.fft.fft(velocity))**2
    freq = 2*pi*np.fft.fftfreq(len(velocity),d=300.)
    return np.sum(power/(1+(freq*seconds)**2))/power.sum()


def rule(v, u, p, alpha, z):
    speed=abs(u).mean()
    energy=np.mean(u*u)
    assert 0<p<1 and alpha>0 and energy>0
    sigma=energy*p/(1-p)
    tau=alpha*speed/sigma
    if z==2:
        lost=np.maximum(0.,-np.diff(v)).sum()
        assert lost>0
        tau=p*v.mean()*(len(v)-1)*300./lost
    if z==0:
        dc=np.mean(u)**2/energy
        gain=dc+(1-dc)/(1+(2*pi*tau/(12.4206012*3600.))**2)
    else:
        gain=memory(u,tau)
    assert 0 < gain <= 1+1e-12
    return dict(method=LAWS[z],prior=alpha,after=alpha*gain,seconds=tau,gain=gain,
                p=p,speed=speed,energy=energy,steady=u.mean())


def pressure(w,g,i,last,j,is_pool,shape,z):
    v=(w.pool_volume if is_pool else w.volume)[i-300:last+1,j].astype(float)
    prior=v[:301]
    if is_pool:
        area=1.255e6*(1-.3722)
        equilibrium=v*area/2.387e6
        reach=3658.19
        depth=prior.mean()/2.387e6
        mouth=45.3 if z==2 else 88.
    else:
        depth=shape["depth"]
        width=shape["width"]
        reach=shape["length"]
        area=reach*width
        mouth=width*np.ptp(prior)/prior.max()
        equilibrium=np.maximum(v-prior.min(),0.)
    seconds=(reach if z==0 else area/mouth)/sqrt(9.81*depth)
    held=relax(equilibrium,seconds,2 if z==2 else 1)[300:]
    assert np.min(held)>=0 and np.min(v[300:]-held)>0 and np.min(v[301:]-held[:-1])>0
    now=equilibrium[300:]
    moved=np.diff(held)
    opposed=moved*np.diff(now)<0
    return held,dict(law=DELAYS[z],seconds=seconds,depth=depth,area=area,mouth=mouth,
                     length=reach,opposite=abs(moved[opposed]).sum()/abs(moved).sum(),
                     tail=abs(moved[np.diff(now)==0]).sum()/abs(moved).sum(),
                     gap=np.max(abs(held-now)))


def partition(w,g,tr,i,last,name,pool,shapes):
    assert i>=300 and g.dt==300 and name in ARMS
    group,z=("control",0) if name=="control" else (name[:-2],int(name[-1])-1)
    active=replace(w,volume=w.volume.astype(float),pool_volume=w.pool_volume.astype(float))
    places=[]
    metadata={}
    saved=tr.net.dispersion.copy()
    assert tr.net is g.net
    if group in ("canal","joint","shoal"):
        for uid in ([297] if group=="shoal" else [205,206,213]):
            a=g.channel_ids.index(uid)
            v=w.volume[i-300:i+1,a].astype(float)
            q=w.flow[i-299:i+1,a].astype(float).mean(axis=1)
            assert abs(shapes[uid]["length"]-g.net.length[a])<1.e-5
            velocity=q*g.net.length[a]/v[1:]
            p=1-1560/1900 if uid==297 else np.ptp(v)/v.max()
            row=rule(v,velocity,p,saved[a],z)
            tr.net.dispersion[a]=row["after"]
            metadata[str(uid)]=row
    if group in ("delay","joint"):
        for label,is_pool in (("cut",False),("west",True)):
            a=pool if is_pool else g.channel_ids.index(205)
            count=1 if is_pool else int(g.net.n[a])
            first=a if is_pool else int(g.net.first[a])
            sl=slice(first,first+count)
            v=(active.pool_volume if is_pool else active.volume)[:,a]
            total=v[i:last+1].copy()
            held,info=pressure(w,g,i,last,a,is_pool,shapes[205],z)
            v[i]-=held[0]
            v[i+1:last+1]-=held[:-1]
            (tr.vp if is_pool else tr.v)[sl]-=held[0]/count
            zone=Side(held/count,(tr.cp if is_pool else tr.c)[sl],"recent" if is_pool else "mixed")
            places.append([is_pool,sl,zone,count,label,total,0.,info])
    whole=[]
    def step(r,block):
        reserve=0.
        j=r-i
        for item in places:
            is_pool,sl,zone,n,label,total,error,_=item
            x=(block.cp if is_pool else block.c)[sl]
            m=(block.vp if is_pool else block.v)[sl]
            mass=zone.move(j,m,x)
            item[6]=max(error,abs(m.sum()+n*zone.water-total[j]))
            if is_pool:
                reserve+=mass
        if j%3==0:
            whole.append((block.vp[pool]*block.cp[pool]+reserve)/w.pool_volume[r,pool])
    def finish():
        tr.net.dispersion[:]=saved
        details={label:dict(zone.receipt(n,g.dt,error),pressure=info)
                 for _,_,zone,n,label,_,error,info in places}
        if metadata:
            details["shear"]=dict(initial_mass=0.,final_mass=0.,channels=metadata)
        assert len(whole)==(last-i)//3 and min(whole)>=0
        return details,np.asarray(whole)
    return active,step,finish
