"""Check selective San Pablo lateral exchange and along-channel survey resolution."""
from datetime import datetime, timezone
from functools import lru_cache
import argparse
import json
from pathlib import Path

import fdmr_py
import numpy as np
from pilot import HORIZON, HOUR, HISTORY, N, evaluate, history, network, require

ARMS = ("single","pablo","suisun","sections","sections_single","cells","fine")
METERS={"s06010":(60,2),"s08010":(353,3),"s08010_b2":(353,3)}
PANEL=("develop","transfer","archive")


def read(folder,name):
    return json.loads((folder/(name+".json")).read_bytes())


def sector(folder, j, split):
    """A 10 m sounding contributes one strip only within the connected water."""
    raw=np.load(folder/"transects.npz")[f"profile_1_{j}"]
    depths=np.sort(raw[raw[:,2]>0,0])
    require(np.isfinite(depths).all() and depths[-1]<0 and depths[0]<-1.6,"transect")
    z=np.unique(np.r_[depths[0]-.01,np.quantile(depths,(np.arange(100)+.5)/100),-4.,-1.6,-.4,0.])
    w=(np.searchsorted(depths,z,"left")+np.searchsorted(depths,z,"right"))*5.
    ratio=np.trapezoid(w,z)/(-depths.sum()*10)
    require(abs(ratio-1)<.01,"section volume mismatch")
    base=read(folder,"bed-sections")["complete"][1]
    cap=np.array(base["width"][-2:])-base["width"][-3]
    w=np.r_[w,w[-1]+cap]
    z=np.r_[z,1.2,5.]
    p=w+np.interp(z,[z[0],-1.6,-.4,1.2,5.],[0.,8.,14.,20.,28.])
    pos=np.searchsorted(z,-1.6)
    lateral=np.maximum(0.,w-w[pos]) if split else w*0.
    deep=(z.tolist(),(w-lateral).tolist(),(p-lateral).tolist())
    side=(z[pos:].tolist(),lateral[pos:].tolist(),lateral[pos:].tolist())
    np.testing.assert_allclose(w, np.asarray(deep[1])+lateral)
    np.testing.assert_allclose(p, np.asarray(deep[2])+lateral)
    return deep,side


@lru_cache
def geometry(folder,mode):
    """Preserve the first eight channel numbers. Extra branches follow them."""
    nodes,main=network(folder,"single")
    _,joined=network(folder,"parallel")
    if mode=="pablo":
        main[1]=joined[1]
        main.append(joined[8])
    elif mode=="suisun":
        main[4:6]=joined[4:6]
        main.extend(joined[9:])
    elif mode in {"sections","sections_single","cells","fine"}:
        edges=[1,*range(nodes,nodes+6),2]
        nodes+=6
        length=main[1][2]/7.
        for j,(a,b) in enumerate(zip(edges,edges[1:])):
            deep,side=sector(folder,j,mode!="sections_single")
            segment=(a,b,length,N[1],[deep]*3)
            if j==0:
                main[1]=segment
            else:
                main.append(segment)
            if mode=="cells":
                for end in (a,b):
                    main.append((end,nodes,length/2,N[1],[side]*3))
                    nodes+=1
            elif mode!="sections_single":
                main.append((a,b,length,N[1],[side]*3))
    else:
        require(mode=="single","unknown case")
    return nodes,main


def run(folder, wave, flows, arm):
    samples=8 if arm=="fine" else 4
    return integrate(geometry(folder,arm),wave,flows,samples)


def integrate(shape, wave, flows, samples, sources=(7,8)):
    """Solve all connected branches together, checking every interior junction."""
    n,segments=shape
    steps=(HISTORY+HORIZON)*samples
    sea=np.interp(np.arange(steps+1)/samples,np.arange(len(wave)),wave)
    initial=([float(sea[0])]*n,[([float(sea[0])]*len(s[4]),[0.]*len(s[4])) for s in segments],[])
    sv=fdmr_py.SaintVenant(n,segments,[],[],[],initial,HOUR/samples,steps,.6,1e-7,
                            [(0,sea[1:].tolist())],[(k,[q]*steps) for k,q in zip(sources,flows,strict=True)],[],[],[])
    sv.set_solver_options(threads=1)
    bottom=[s[4][0][0][0] for s in segments]
    depth=float("inf")
    errs=error=0.
    trace=[]
    for step in range(1,steps+1):
        sv.step([],[])
        z=sv.node_levels()
        q=sv.end_flows()
        balance=[0.]*n
        balance[sources[0]],balance[sources[1]]=flows
        speeds=[]
        for i,(a,b,*_) in enumerate(segments):
            balance[a]-=q[2*i]
            balance[b]+=q[2*i+1]
            level,flow,area=sv.channel(i)[:3]
            depth=min(depth,min(level)-bottom[i])
            if i in (0,3):
                speeds.append(flow[-1]/area[-1])
        error=max(error,max(map(abs,balance[1:])))
        errs=max(errs,abs(sea[step]-z[0]))
        require(np.isfinite(z).all() and np.isfinite(q).all(),"nonfinite")
        if step>=(HISTORY-72)*samples:
            trace.append([z[4],z[5],speeds[1],speeds[0],z[1],z[2],q[2],q[3],q[13],q[15]])
    require(error<.01 and errs<1e-6 and depth>0,"hydraulic test")
    result=np.asarray(trace)[::samples//4]
    require(np.isfinite(result).all() and result.shape==((72+HORIZON)*4+1,10),"sampling")
    return result,dict(closure_m3s=float(error),boundary_m=float(errs),depth_m=float(depth))


def starts(folder, phase):
    archive=phase=="archive"
    epoch="transfer" if archive else phase
    sea=float(np.nanmean(np.load(folder/"fit-inputs.npz")["obs"][:,1]))
    data=np.load(folder/(epoch+"-inputs.npz"))
    prediction=np.load(folder/(epoch+"-levels.npz"))
    tidal=prediction["long"]
    t,obs=data["t"],data["obs"]
    noaa=np.load(folder/"forecasts.npz")
    source=read(folder,"dwr-fixed" if archive else "inland-drivers")
    meters={k:data[k] for k in METERS if k in data.files}
    for day,agencies in source.items():
        if archive and not day.startswith("202412"):continue
        if not archive and day[:4]!=("2023" if phase=="develop" else "2024"):continue
        issue=int(datetime.strptime(day,"%Y%m%d").replace(hour=9,tzinfo=timezone.utc).timestamp())
        try:
            require(all(agencies[k]["eligible"] for k in ("11447650","11303500")),"river support")
            flows=[agencies[k]["mean_m3_s"] for k in ("11447650","11303500")]
            pre=history(obs,t,issue)
            (idx,)=np.flatnonzero(prediction["t"]==issue)
            forecast=tidal[idx]
            gate=forecast[:,1]
            wave=np.r_[pre,(pre[-1]+gate[0])/2,gate]-sea
            require(np.isfinite(wave).all(),"gate")
            targets=issue+HOUR*np.arange(1,HORIZON+1)
            indices=np.searchsorted(t,targets)
            require(np.array_equal(t[indices],targets),"stage clock")
            extra={}
            if archive:
                (i,)=np.flatnonzero(noaa["issues"]==issue)
                extra["noaa"]=noaa["stage"][i,1:,5:7]
                extra["posted"]=targets[:48]>noaa["published"][i]
            yield day,dict(issue=issue,wave=wave,flows=flows,meters=meters,
                           measured=obs[indices,5:7],local=forecast[:,5:7],
                           prior=obs[np.searchsorted(t,issue+np.arange(-72,0)*HOUR),5:7],**extra)
        except (IndexError,ValueError) as exc:
            yield day,str(exc)


def current_rows(launches,name,matched):
    bearing,idx=METERS[name]
    axis=np.array([np.sin(np.deg2rad(bearing)),np.cos(np.deg2rad(bearing))])
    source=[]
    for case in launches:
        if name not in case["meters"]:continue
        raw=case["meters"][name]
        hours=(raw[:,0]-case["issue"])/HOUR
        mask=(hours>0)&(hours<=48)&np.isfinite(raw[:,1:5]).all(1)
        if matched:mask &= raw[:,5]==1
        if mask.sum()<30:continue
        models={"published_current":raw[mask,3:5],"measured":raw[mask,1:3]}
        for key,line in case["trace"].items():
            speed=np.interp(hours[mask],np.arange(-72*4,HORIZON*4+1)/4,line[:,idx])
            models[key]=speed[:,None]*axis
        source.append(models)
    if not source:
        return {"starts":0,"hours":0}
    m={k:np.vstack([r[k] for r in source]) for k in source[0]}
    observed=m.pop("measured")
    result={}
    for key,v in m.items():
        vector_rmse=float(np.mean(np.sum((v-observed)**2,axis=1))**.5)
        opposed=int(np.sum((v @ axis)*(observed @ axis)<0))
        result[key]=dict(vector_rmse_cm_s=vector_rmse*100, opposite_hours=opposed,
                         peak_cm_s=float(np.max(np.linalg.norm(v,axis=1))*100))
    return dict(starts=len(source),hours=len(observed),
                observed_peak_cm_s=float(np.max(np.linalg.norm(observed,axis=1))*100),models=result)


def panels(launches, arms=ARMS, primary="sections"):
    n=len(launches)
    stage={k:np.array([c["trace"][k][72*4+4::4,:2] for c in launches]) for k in arms}
    stage["local"]=np.stack([c["local"] for c in launches])
    y=np.stack([c["measured"] for c in launches])
    short={k:v[:,:48] for k,v in stage.items()}
    common=np.ones((n,48,1),bool)
    a={}
    if "noaa" in launches[0]:
        short["noaa"]=np.stack([c["noaa"] for c in launches])
        a["posted"]=evaluate(y[:,:48],short,40,np.stack([c["posted"] for c in launches])[:,:,None])
    a["48h"]=evaluate(y[:,:48],short,40,common)
    a["14d"]=evaluate(y,stage,269,np.ones_like(y,dtype=bool))
    a["day14"]=evaluate(y[:,-24:],{k:v[:,-24:] for k,v in stage.items()},20,common[:,:24])
    a["step_rms_cm"]=float(100*np.mean((stage["fine"]-stage[primary])**2)**.5)
    a["current"]={name:{tag:current_rows(launches,name,matched)
                         for tag,matched in (("all",False),("depth",True))} for name in METERS}
    return a


def generate(folder,phase):
    pending={}
    accepted=[]
    for day,case in starts(folder,phase):
        if isinstance(case,str):
            pending[day]=case
            continue
        case["trace"]={}
        case["checks"]={}
        for arm in ARMS:
            try:
                trace,support=run(folder,case["wave"],case["flows"],arm)
                case["trace"][arm]=trace
                case["checks"][arm]=support
            except (ValueError,RuntimeError) as e:
                pending[day+"-"+arm]=str(e)[:140]
        if len(case["trace"])==len(ARMS):
            accepted.append(case)
    return pending,accepted


def replay(folder):
    output={}
    for phase in PANEL:
        pending,cases=generate(folder,phase)
        overview=dict(excluded=pending,accepted={str(c["issue"]):c["checks"] for c in cases})
        if cases:
            overview.update(panels(cases))
        output[phase]=overview
    return output


if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("study",type=Path)
    p.add_argument("out",type=Path)
    args=p.parse_args()
    args.out.write_text(json.dumps(replay(args.study),indent=2,allow_nan=False)+"\n")
