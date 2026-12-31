"""Match the two eastern ports to passive tidal storage with a wave condition."""
from functools import lru_cache
from pathlib import Path
import argparse
import json

import fdmr_py
import numpy as np

from east import INLAND, calculate, slopes
from pilot import HOUR, HISTORY, HORIZON, require
from sweep import starts, geometry, PANEL
from transverse import waterway, score


def section(profile):
    z,w,_=map(np.array,profile)
    h=np.r_[z[z<0],0.]
    top=np.interp(h,z,w)
    area=np.trapezoid(top,h)
    return float(top[-1]),float(np.sqrt(9.80665*area*top[-1]))


@lru_cache
def reservoirs():
    """Allocate each inland link once using distance to its midpoint."""
    links=[]
    dist=np.full((13,13),np.inf)
    np.fill_diagonal(dist,0.)
    entrance=np.zeros(2)
    for a,b,kilometres,lo,hi,base,cap,_ in INLAND:
        length=1000*kilometres
        dist[a,b]=dist[b,a]=min(dist[a,b],length)
        profiles=slopes(lo,hi,base,cap)
        width=float(np.mean([section(s)[0] for s in profiles]))
        links.append((a,b,length,width))
        if a<2:
            entrance[a]+=section(profiles[0])[1]
    for j in range(len(dist)):
        dist=np.minimum(dist,dist[:,j,None]+dist[None,j,:])
    amount=np.zeros(2)
    for a,b,length,width in links:
        walk=np.minimum(dist[:2,a],dist[:2,b])+length*.5
        nearest=walk==walk.min()
        amount+=width*length*nearest/nearest.sum()
    require(np.all(np.isfinite(dist)) and np.min(amount)>0 and np.min(entrance)>0,"disconnected receiver")
    return amount,entrance


def make(folder,mode):
    if mode=="transverse":
        n,segments=waterway(folder,"across")[0]
    else:
        n,segments=geometry(folder,"single")
    surface,entrance=reservoirs()
    y=np.array([section(segments[k][-1][-1])[1] for k in (6,7)])
    if mode=="entry":
        y=entrance.copy()
    if mode=="common":
        response=np.ones((2,2))/surface.sum()
    else:
        response=np.diag(1./surface)
    return n,segments,y,response,surface


def sea_ramp(case):
    wave=case["wave"].copy()
    wave[:25]*=(1-np.cos(np.linspace(0,np.pi,25)))/2
    return dict(wave=wave,flows=case["flows"])


def solve(folder,case,mode):
    case=sea_ramp(case)
    if mode in ("single","full"):
        return calculate(folder,case,mode)
    n,segments,y,response,area=make(folder,mode)
    samples=8 if mode=="fine" else 4
    dt=HOUR/samples
    theta=.6
    steps=(HISTORY+HORIZON)*samples
    wave=case["wave"]
    flows=np.asarray(case["flows"])
    sea=np.interp(np.arange(steps+1)/samples,np.arange(len(wave)),wave)
    initial=([0.]*n,[([0.]*len(s[4]),[0.]*len(s[4])) for s in segments],[])
    sv=fdmr_py.SaintVenant(n,segments,[],[],[],initial,dt,steps,theta,1e-7,
                           [(0,sea[1:].tolist())],[(7,[flows[0]]*steps),(8,[flows[1]]*steps)],[],[],[])
    sv.set_solver_options(threads=1)
    head=np.zeros(2)
    total=np.zeros(2)
    old=np.zeros(2)
    prior=np.zeros(2)
    volume_error=closure=boundary=fit=0.
    max_iter=0
    depth=float("inf")
    history=[]
    trace=[]
    bottom=[s[4][0][0][0] for s in segments]
    jacobian=None

    def trial(exchange):
        # Evaluate the boundary residual by taking a disposable full step.
        sv.restore()
        parts=sv.step([],[(7,-float(exchange[0])),(8,-float(exchange[1]))])
        require(parts==1,"subdivided exchange time integral")
        end=np.array(sv.node_levels()[7:9])
        receiver=head+response@(dt*(theta*exchange+(1-theta)*old))
        return exchange-y*(end-receiver)

    for step in range(1,steps+1):
        sv.save()
        exchange=old+(old-prior)
        residual=trial(exchange)
        for it in range(12):
            err=float(np.max(np.abs(residual)))
            if err<.002:
                break
            if jacobian is None or it==5:
                jacobian=np.column_stack([trial(exchange+dq)-residual for dq in np.eye(2)])
            dq=np.linalg.solve(jacobian,-residual)
            exchange+=dq
            r=trial(exchange)
            jacobian+=np.outer(r-residual-jacobian@dq,dq)/(dq@dq)
            residual=r
        else:
            raise ValueError("wave boundary convergence")
        fit=max(fit,err)
        max_iter=max(max_iter,it)
        # The channel storage update uses the same theta-weighted flux.
        dv=dt*(theta*exchange+(1-theta)*old)
        head+=response@dv
        total+=dv
        if mode=="common":
            err=abs(head[0]*area.sum()-total.sum())
        else:
            err=np.max(np.abs(head*area-total))
        volume_error=max(volume_error,float(err))
        prior,old=old,exchange
        z=sv.node_levels()
        q=sv.end_flows()
        balance=[0.]*n
        balance[7],balance[8]=flows-exchange
        speeds=[]
        for i,(a,b,*_) in enumerate(segments):
            balance[a]-=q[2*i]
            balance[b]+=q[2*i+1]
            height,flow,wet=sv.channel(i)[:3]
            depth=min(depth,min(height)-bottom[i])
            if i in (0,3):
                speeds.append(flow[-1]/wet[-1])
        closure=max(closure,max(map(abs,balance[1:])))
        boundary=max(boundary,abs(sea[step]-z[0]))
        require(np.isfinite(z).all() and np.isfinite(q).all() and np.isfinite(head).all(),"nonfinite")
        if step>=(HISTORY-72)*samples:
            trace.append([z[4],z[5],speeds[1],speeds[0],z[1],z[2],q[2],q[3],q[13],q[15]])
        if step>HISTORY*samples:
            history.append([*head,*exchange])
    require(closure<.01 and boundary<1e-6 and depth>0 and fit<.01 and volume_error<.01,
            f"hydraulic check {closure} {boundary} {depth} {fit} {volume_error}")
    m=np.asarray(history)
    return np.asarray(trace)[::samples//4],dict(depth_m=depth,closure_m3s=closure,boundary_m=boundary,
            admittance_m2s=y.tolist(),area_m2=area.tolist(),volume_closure_m3=volume_error,
            swing_m=np.ptp(m[:,:2],axis=0).tolist(),exchange_sd_m3s=m[:,2:].std(axis=0).tolist(),
            mismatch_m3s=fit,iterations=max_iter)


ARMS=("single","full","separate","common","entry","transverse","fine")


def replay(folder):
    report={}
    for group in PANEL:
        skipped={}
        rows=[]
        diagnostics={}
        for day,case in starts(folder,group):
            if isinstance(case,str):
                skipped[day]=case
                continue
            case["trace"]={}
            diagnostics[day]={}
            for mode in ARMS:
                try:
                    arr,checks=solve(folder,case,mode)
                except (ValueError,RuntimeError,np.linalg.LinAlgError) as e:
                    skipped[day+"-"+mode]=str(e)[:240]
                    continue
                diagnostics[day][mode]=checks
                case["trace"][mode]=arr
            rows.append(case)
            print(group,day,len(case["trace"]),flush=True)
        result={"skipped":skipped,"checks":diagnostics}
        for mode in ARMS[1:]:
            pairs=[{**c,"trace":{k:c["trace"][k] for k in ("single",mode)}} for c in rows
                   if {"single",mode}.issubset(c["trace"])]
            if pairs:
                result[mode]=score(pairs,mode)
        errors=[(r["trace"]["fine"]-r["trace"]["separate"])[292::4,:2] for r in rows
                if {"separate","fine"}.issubset(r["trace"])]
        if errors:
            result["clock_rms_cm"]=float(100*np.mean(np.stack(errors)**2)**.5)
        report[group]=result
    return report


if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("study",type=Path)
    p.add_argument("out",type=Path)
    args=p.parse_args()
    result=replay(args.study)
    with args.out.open("x") as f:
        json.dump(result,f,indent=2,allow_nan=False)
        f.write("\n")
