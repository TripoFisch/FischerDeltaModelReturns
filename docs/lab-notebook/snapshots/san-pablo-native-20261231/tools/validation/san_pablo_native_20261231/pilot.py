"""Run the installed Sturgeon hydraulic solver on the mapped northern Bay corridor."""
from datetime import datetime, timezone
import argparse
import io
import json
from pathlib import Path

import fdmr_py
import numpy as np

HOUR = 3600
HISTORY = 96
HORIZON = 336
STATIONS = ("Martinez", "Port Chicago")
# Ends and roughness from the inherited C100C/BANK configuration.
ENDS = [(0,1),(1,2),(2,3),(3,4),(4,5),(5,6),(6,7),(6,8)]
N = (.019,.020,.021,.024,.021,.021,.021,.021)
MODES = ("single", "parallel", "banks", "storage")


def require(ok, message):
    if not ok:
        raise ValueError(message)


def network(folder, mode):
    """Represent channel and lateral water in parallel, or as one-ended stores."""
    require(mode in MODES, "unknown geometry")
    profiles = json.loads((folder/"bed-sections.json").read_bytes())["complete"]
    nodes, deep, sides = 9, [], []
    for k, ((a,b), n, row) in enumerate(zip(ENDS,N,profiles,strict=True)):
        z,w,p = (np.array(row[key],float) for key in ("heights","width","perimeter"))
        length = float(row["length"])
        side = np.zeros_like(w)
        if mode != "single" and k in (1,4,5):
            depth = 4. if mode=="banks" else 1.6
            (j,) = np.flatnonzero(np.isclose(z,-depth,atol=1e-9,rtol=0))
            side = np.maximum(w-w[j],0.)
            if mode != "banks":
                np.testing.assert_allclose(side,row["side"])
            sec = (z[j:].tolist(),side[j:].tolist(),side[j:].tolist())
            if mode == "storage":
                for endpoint in (a,b):
                    sides.append((endpoint,nodes,length/2,n,[sec]*3))
                    nodes+=1
            else:
                sides.append((a,b,length,n,[sec]*5))
        sec = (z.tolist(), (w-side).tolist(), (p-side).tolist())
        np.testing.assert_allclose(np.asarray(sec[1])+side,w)
        np.testing.assert_allclose(np.asarray(sec[2])+side,p)
        deep.append((a,b,length,n,[sec]*5))
    return nodes, deep+sides


def route(folder, waves, flows, mode="parallel", dt=900):
    """waves contain hourly stage anomalies from issue-96 h through issue+336 h."""
    require(dt in (900,450) and np.shape(waves)==(HISTORY+HORIZON+1,), "forcing grid")
    require(np.isfinite(waves).all() and len(flows)==2 and np.isfinite(flows).all(),"nonfinite driver")
    n, reaches=network(folder,mode)
    samples=HOUR//dt
    steps=samples*(HISTORY+HORIZON)
    sea=np.interp(np.arange(steps+1)/samples, np.arange(len(waves)),waves)
    state=([float(sea[0])]*n,[([float(sea[0])]*len(seg[4]),[0.]*len(seg[4])) for seg in reaches],[])
    solver=fdmr_py.SaintVenant(n,reaches,[],[],[],state,float(dt),steps,.6,1e-7,
                                [(0,sea[1:].tolist())],[(7,[flows[0]]*steps),(8,[flows[1]]*steps)],[],[],[])
    solver.set_solver_options(threads=1)
    bottom=[c[4][0][0][0] for c in reaches]
    min_depth, error, forcing_error, parts=float("inf"),0.,0.,0
    records=[]
    for step in range(1,steps+1):
        parts=max(parts,solver.step([],[]))
        z=solver.node_levels()
        q=solver.end_flows()
        balance=[0.]*n
        balance[7],balance[8]=flows
        for k,(a,b,*_) in enumerate(reaches):
            balance[a]-=q[2*k]
            balance[b]+=q[2*k+1]
            min_depth=min(min_depth,min(solver.channel(k)[0])-bottom[k])
        forcing_error=max(forcing_error,abs(sea[step]-z[0]))
        error=max(error,max(map(abs,balance[1:])))
        require(np.isfinite(z).all() and np.isfinite(q).all(),"nonfinite solution")
        if step% samples == 0 and step>HISTORY*samples:
            # Signed current toward the east. Terminal stores have no through-flow.
            records.append([z[4],z[5],z[1],z[2],q[2],q[3],q[7],
                            q[16] if mode!="single" else 0.,
                            -q[18] if mode=="storage" else q[17] if mode!="single" else 0.])
    info=dict(min_depth_m=float(min_depth), max_junction_m3s=float(error),
              max_boundary_m=float(forcing_error), max_substeps=int(parts))
    require(min_depth>0 and error<.01 and forcing_error<1e-6, f"hydraulic check {info}")
    return np.array(records), info


def history(obs,t,issue):
    prior=obs[(t>=issue-HISTORY*HOUR)&(t<issue),1]
    ok=np.isfinite(prior)
    require(len(prior)==HISTORY and ok.sum()>=90 and ok[-1],"coastal history")
    return np.interp(np.arange(HISTORY),np.flatnonzero(ok),prior[ok])


def evaluate(obs,models,minimum,gate):
    matched=gate & np.isfinite(obs)
    for a in models.values():
        matched &= np.isfinite(a)
    matched &= (matched.sum(axis=1)>=minimum)[:,None,:]
    counts=matched.sum(axis=1)
    response={}
    for j,site in enumerate(STATIONS):
        good=counts[:,j]>0
        out=dict(starts=int(good.sum()),hours=int(counts[:,j].sum()),centered_cm={})
        if not good.any():
            response[site]=out
            continue
        for arm,a in models.items():
            err=np.where(matched[good,:,j],a[good,:,j]-obs[good,:,j],np.nan)
            err-=np.nanmean(err,axis=1,keepdims=True)
            out["centered_cm"][arm]=float(100*np.sqrt(np.nanmean(err**2)))
        response[site]=out
    return response


def replay(folder):
    sea_mean=float(np.nanmean(np.load(folder/"fit-inputs.npz")["obs"][:,1]))
    tide=np.load(folder/"transfer-levels.npz")
    obs_file=np.load(folder/"transfer-inputs.npz")
    t,obs=obs_file["t"],obs_file["obs"]
    met,clock=tide["long"],tide["t"]
    noaa=np.load(folder/"forecasts.npz")
    forecasts=noaa["stage"]
    usgs,dwr=[json.loads((folder/name).read_bytes()) for name in ("river.json","dwr-fixed.json")]
    issues,record=[],[]
    results={k:[] for k in (*MODES,"fine","local","noaa","observed")}
    saved={}
    exclusions={}
    for i,ts in enumerate(noaa["issues"]):
        issue=int(ts)
        day=datetime.fromtimestamp(issue,timezone.utc).strftime("%Y%m%d")
        source=None
        for typ,src in (("USGS",usgs),("DWR",dwr)):
            if day in src and all(src[day][k]["eligible"] for k in ("11447650","11303500")):
                flows=[src[day][k]["mean_m3_s"] for k in ("11447650","11303500")]
                source=typ
                break
        if not source:
            exclusions[day]="missing inflow"
            continue
        (idx,)=np.flatnonzero(clock==issue)
        try:
            pre=history(obs,t,issue)
        except ValueError as e:
            exclusions[day]=str(e)
            continue
        gate=met[idx,:,1]
        wave=np.r_[pre,(pre[-1]+gate[0])/2,gate]-sea_mean
        daily={}
        for mode in (*MODES,"fine"):
            try:
                calc,info=route(folder,wave,flows,"parallel" if mode=="fine" else mode,450 if mode=="fine" else 900)
                daily[mode]=info
                saved[day+"_"+mode]=calc
            except (ValueError,RuntimeError) as exc:
                daily[mode]=str(exc)
        record.append(dict(issue=issue,source=source,flow_m3s=flows,support=daily))
        if any(type(v) is str for v in daily.values()):
            exclusions[day]="at least one hydraulic arm failed"
            continue
        issues.append(i)
        targets=issue+HOUR*np.arange(1,HORIZON+1)
        indices=np.searchsorted(t,targets)
        require(np.array_equal(t[indices],targets),"gauge target times")
        for mode in daily:
            results[mode].append(saved[day+"_"+mode][:,:2])
        results["observed"].append(obs[indices,5:7])
        results["local"].append(met[idx,:,5:7])
        results["noaa"].append(forecasts[i,1:,5:7])
    report={"runs":record,"exclusions":exclusions}
    if issues:
        model={k:np.stack(v) for k,v in results.items()}
        measured=model.pop("observed")
        clock=noaa["issues"][issues,None]+np.arange(1,49)[None,:]*HOUR
        short={k:v[:,:48] for k,v in model.items()}
        report["48h"]=evaluate(measured[:,:48],short,40,np.ones_like(clock,dtype=bool)[:,:,None])
        report["posted"]=evaluate(measured[:,:48],short,40,(clock>noaa["published"][issues,None])[:,:,None])
        del model["noaa"]
        report["14d"]=evaluate(measured,model,269,np.ones(measured.shape,dtype=bool))
        report["step_change_rms_cm"]=float(100*np.sqrt(np.mean((model["fine"]-model["parallel"])**2)))
    return report,saved


if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("study",type=Path)
    parser.add_argument("out",type=Path)
    args=parser.parse_args()
    result,traces=replay(args.study)
    args.out.mkdir(exist_ok=True)
    (args.out/"result.json").write_text(json.dumps(result,indent=2,allow_nan=False)+"\n")
    np.savez_compressed(args.out/"native.npz",**traces)
