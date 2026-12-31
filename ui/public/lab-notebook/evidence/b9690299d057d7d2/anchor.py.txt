"""Predict the unforced neighbor and quantify the required water exchange."""
from pathlib import Path
import argparse
import json
import fdmr_py
import numpy as np

from pilot import HORIZON,HOUR,HISTORY,STATIONS,evaluate,require
from sweep import starts,geometry,PANEL,current_rows,METERS,read
from transverse import waterway

WEST="9414290"
SITES=("9415102","9415144")


def offsets(folder):
    shore=read(folder,"shore")
    zero=read(folder,"sections")["equivalent_msl_navd88"]
    return np.array([shore[k]["storage"]["mllw_navd88_m"]-zero for k in [WEST,*SITES]])


def route(shape,forcing,flows,samples,site=None,height=None):
    steps=(HISTORY+HORIZON)*samples
    initial_time=np.arange(steps+1)/samples
    sea=np.interp(initial_time,np.arange(len(forcing)),forcing)
    n,links=shape
    fixed=[(0,sea[1:].tolist())]
    if site is not None:
        require(np.isfinite(height).all() and len(height)==len(sea),"stage support")
        fixed.append((site+4,height[1:].tolist()))
    initial=([0.]*n,[([0.]*len(s[4]),[0.]*len(s[4])) for s in links],[])
    sv=fdmr_py.SaintVenant(n,links,[],[],[],initial,HOUR/samples,steps,.6,1e-7,
                            fixed,[(7,[flows[0]]*steps),(8,[flows[1]]*steps)],[],[],[])
    sv.set_solver_options(threads=1)
    bottom=[s[4][0][0][0] for s in links]
    closure=boundary=0.
    depth=float("inf")
    trace=[[0.]*4]
    fluxes=[]
    for step in range(1,steps+1):
        sv.step([],[])
        z,q=sv.node_levels(),sv.end_flows()
        require(np.isfinite(z).all() and np.isfinite(q).all(),"nonfinite")
        budget=[0.]*n
        budget[7],budget[8]=flows
        speed=[]
        for k,(a,b,*_) in enumerate(links):
            budget[a]-=q[2*k]
            budget[b]+=q[2*k+1]
            levels,flow,area=sv.channel(k)[:3]
            depth=min(depth,min(levels)-bottom[k])
            if k in (0,3):
                speed.append(flow[-1]/area[-1])
        if site is not None:
            # Positive means a net source would be needed at the stage boundary.
            j=site+4
            if step>HISTORY*samples:
                fluxes.append((-budget[j],q[2*j-1],q[2*j]))
            budget[j]=0.
            boundary=max(boundary,abs(z[j]-height[step]))
        closure=max(closure,max(map(abs,budget[1:])))
        boundary=max(boundary,abs(z[0]-sea[step]))
        trace.append([z[4],z[5],speed[1],speed[0]])
    require(closure<.01 and boundary<1e-6 and depth>0,"hydraulic check")
    checks=dict(unconstrained_mismatch_m3s=closure,boundary_m=boundary,minimum_depth_m=depth)
    if fluxes:
        residual,left,right=np.stack(fluxes).T
        checks.update(source_mean_m3s=float(residual.mean()),
                      source_rms_m3s=float(np.sqrt(np.mean(residual**2))),
                      source_abs_peak_m3s=float(np.abs(residual).max()),
                      toward_inland_left_rms_m3s=float(np.sqrt(np.mean(left**2))),
                      toward_inland_right_rms_m3s=float(np.sqrt(np.mean(right**2))))
    return np.stack(trace),checks


def tide(case,datum,reference,site,adjust,samples):
    p=case["prior"][:,site]
    good=np.isfinite(p)
    require(good.sum()>=58 and good[-1],"insufficient past gauge")
    previous=np.interp(np.arange(72),np.flatnonzero(good),p[good])
    y=case["local"][:,site]
    start=(HISTORY-72)*samples
    model=reference[start:HISTORY*samples:samples,site]
    shift=np.mean((model-p)[good]) if adjust else datum[site+1]
    wave=np.r_[previous,(previous[-1]+y[0])/2,y]+shift
    level=reference[:,site].copy()
    t=np.arange(len(level)-start)/samples
    w=.5*(1.-np.cos(np.pi*np.clip(t/24,0,1)))
    level[start:]=(1.-w)*level[start:]+w*np.interp(t,np.arange(len(wave)),wave)
    return level,float(shift-datum[site+1])


def score(cases,mode,site):
    other=1-site
    y=np.stack([c["measured"][:,other] for c in cases])
    arr={k:np.stack([c["trace"][k][292::4,other] for c in cases])+cases[0]["datum"][other+1]*-1
         for k in ("control",mode)}
    arr["local"]=np.stack([c["local"][:,other] for c in cases])
    name=STATIONS[other]
    out=dict(forced_stage=STATIONS[site],scored_stage=name)
    def panel(duration,need,mask):
        cols={k:v[:,:duration,None] for k,v in arr.items() if v.shape[1]>=duration}
        obs=y[:,:duration,None]
        # Use a single column; the site label is assigned outside this helper.
        wide=np.concatenate((obs,np.full_like(obs,np.nan)),axis=2)
        result=evaluate(wide,cols,need,mask[:,:,None])[STATIONS[0]]
        good=mask&np.isfinite(obs[:,:,0])
        for v in cols.values():
            good &= np.isfinite(v[:,:,0])
        good &= (good.sum(axis=1)>=need)[:,None]
        if good.any():
            result["mean_error_cm"]={k:float(100*np.mean((v-obs)[:,:,0][good])) for k,v in cols.items() if k!="noaa"}
        return result
    out["14d"]=panel(HORIZON,269,np.ones_like(y,dtype=bool))
    if "noaa" in cases[0]:
        arr["noaa"]=np.stack([c["noaa"][:,other] for c in cases])
        out["posted"]=panel(48,40,np.stack([c["posted"] for c in cases]))
    out["48h"]=panel(48,40,np.ones_like(y[:,:48],dtype=bool))
    out["current"]={m:{tag:current_rows(cases,m,need) for tag,need in [("all",False),("depth",True)]} for m in METERS}
    return out


def replay(folder):
    datum=offsets(folder)
    sea=float(np.nanmean(np.load(folder/"fit-inputs.npz")["obs"][:,1]))
    reports={}
    for group in PANEL:
        checks={}
        skipped={}
        panel={}
        clocks={k:[] for k in SITES}
        for day,case in starts(folder,group):
            if isinstance(case,str):
                skipped[day]=case
                continue
            checks[day]={}
            ocean=case["wave"]+sea+datum[0]
            ocean[:25]*=(1-np.cos(np.linspace(0,np.pi,25)))/2
            traces={}
            for family,shape,samples in [
                    ("geodetic",geometry(folder,"single"),4),
                    ("transverse",waterway(folder,"across")[0],4),
                    ("fine",geometry(folder,"single"),8)]:
                try:
                    ref,base=route(shape,ocean,case["flows"],samples)
                except (ValueError,RuntimeError) as e:
                    skipped[day+family]=str(e)[:180]
                    continue
                checks[day][family+"_control"]=base
                for site in (0,1):
                    for adjust in ([False,True] if family=="geodetic" else [False]):
                        key=SITES[site]+"_"+("offset" if adjust else family)
                        try:
                            h,shift=tide(case,datum,ref,site,adjust,samples)
                            run,diag=route(shape,ocean,case["flows"],samples,site,h)
                        except (RuntimeError,ValueError) as e:
                            skipped[day+key]=str(e)[:180]
                            continue
                        diag["offset_departure_m"]=shift
                        checks[day][key]=diag
                        stride=slice((HISTORY-72)*samples,None,samples//4)
                        sub={"control":ref[stride],key:run[stride]}
                        traces[key]=sub[key]
                        panel.setdefault((site,key),[]).append({**case,"trace":sub,"datum":datum})
            for i,k in enumerate(SITES):
                if {k+"_fine",k+"_geodetic"}.issubset(traces):
                    delta=(traces[k+"_fine"]-traces[k+"_geodetic"])[292::4,1-i]
                    clocks[k].append(delta)
            print(group,day,len(checks[day]),flush=True)
        res={key:score(rows,key,site) for (site,key),rows in panel.items()}
        res.update(checks=checks,skipped=skipped,
                   clock_rms_cm={k:float(100*np.sqrt(np.mean(np.stack(v)**2))) for k,v in clocks.items() if v})
        reports[group]=res
    return reports

if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("study",type=Path)
    p.add_argument("out",type=Path)
    args=p.parse_args()
    result=replay(args.study)
    with args.out.open("x") as f:
        json.dump(result,f,indent=2,allow_nan=False)
        f.write("\n")
