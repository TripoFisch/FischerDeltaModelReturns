"""Native 1D physical flume experiment, with two uncalibrated losses."""
import json
import math
import sys
from collections import Counter, deque

import numpy as np
import fdmr_py
from marsh import HERE, MC, save, sha

DATA=HERE/"flume-sections.json"
INPUTS=json.loads(DATA.read_bytes())
assert INPUTS["selected_sha256"]=="28696f8797a5befeeb3fbc7aa602361c5d0154388872e3f3f60ee2eebf24a9b7"
B=INPUTS["width_m"]
TOP=INPUTS["wall_height_m"]
BLOCKS=INPUTS["cases"]
BASE=(1,.009,1.,"mean_m")
SCENARIOS=dict(reference=BASE,fine=(2,.009,1.,"mean_m"),
               smooth=(1,.008,1.,"mean_m"),rough=(1,.010,1.,"mean_m"),
               center=(1,.009,1.,"median_m"),equal_samples=(1,.009,1.,"arithmetic_m"),
               lower=(1,.009,.97,"mean_m"),upper=(1,.009,1.03,"mean_m"))
LOSSES=dict(level=0.,deflection=1.,jet=(1+2/math.pi)**2-1)


def locations(c):
    """Distance from the modeled inlet or from the intersection center."""
    result=[]
    for s in BLOCKS[c]["sections"]:
        d=s["coord"]
        if s["at"]=="y":
            axis=2
            length=(.5-d)*B
        elif d<0:
            axis=1
            length=(-.5-d)*B
        else:
            axis=0
            length=INPUTS["approach_length_m"]-d*B
        assert length>0
        result.append((axis,length))
    L=[INPUTS["approach_length_m"]+.5*B,result[3][1],result[9][1]]
    assert all(v<=L[k] for k,v in result)
    return L,result


def settle(q,h1,h2,lengths,scale,n,K):
    dt=.05/scale
    end=int(240/dt)
    count=int(10/dt)
    radius=h2*B/(B+2*h2)
    branch_n=math.sqrt(n*n+K*radius**(4/3)/(2*9.80665*lengths[2]))
    level=.5*(h1+h2)
    channels=[]
    state=[]
    m=0
    for k,(u,v) in enumerate(((0,1),(1,2),(1,3))):
        L=lengths[k]
        m=1+int(round(L/B*scale*8))
        sec=([0.,TOP],[B,B],[B,B+2*TOP])
        channels.append((u,v,L,branch_n if k==2 else n,[sec]*m))
        state.append(([level]*m,[0.]*m))
    nodes=[level]*4
    # Both outlets are free to take any discharge. The starting
    # channel flows are all zero, giving equal shares at rest.
    stage=[(j,[level+(v-level)*min(1.,(t+1)/count) for t in range(end)])
           for j,v in ((2,h1),(3,h2))]
    flow=[(0,[q*min(1.,(t+1)/count) for t in range(end)])]
    solver=fdmr_py.SaintVenant(4,channels,[],[],[],(nodes,state,[]),
                dt,end,.7,1.e-9,stage,flow,[])
    worst=peak=minimum=0.
    low=level
    high=level
    totals=Counter()
    ring=deque(maxlen=count)
    result=dict(branch_n=branch_n,loss=K,lengths_m=lengths,intervals=[len(v[4])-1 for v in channels],
                dt=dt,total_m3s=q,prescribed_m=[h1,h2],status="running")
    norm=max(q,.001)
    for i in range(end):
        try:
            totals[solver.step([],[])]+=1
        except ValueError as e:
            result.update(status="failed",failed_step=i+1,reason=str(e),nsteps=dict(totals))
            return result,None
        z0,q0,_=solver.channel(0)
        z1,q1,_=solver.channel(1)
        z2,q2,_=solver.channel(2)
        peak=max(peak,abs(z1[-1]-stage[0][1][i]),abs(z2[-1]-stage[1][1][i]))
        worst=max(worst,abs(q0[-1]-q1[0]-q2[0])/norm)
        high=max(high,max(z0),max(z1),max(z2))
        low=min(low,min(z0),min(z1),min(z2))
        minimum=min(minimum,q2[-1],q1[-1])
        if (i+1)%int(120/dt)>=int(110/dt) or (i+1)%int(120/dt)==0:
            ring.append((q2[-1]/norm,(q1[-1]+q2[-1])/norm,z0+z1+z2))
        if (i+1)%int(120/dt):continue
        assert len(ring)==count
        f=np.array([a for a,b,z in ring])
        qout=np.array([b for a,b,z in ring])
        spread=np.ptp(np.array([z for a,b,z in ring]),axis=0).max()
        error=abs(qout.mean()-q/norm)
        stable=np.ptp(f)<1.e-4 and spread<1.e-5 and error<1.e-4
        if stable or i+1==end:
            fraction=f.mean()
            status="steady" if stable else "unsettled"
            if low<=0 or high>TOP:status="outside_section"
            if peak>1e-10 or worst>1e-6:status="boundary_failure"
            result.update(status=status,elapsed=(i+1)*dt,nsteps=dict(totals),
                  stage_closure=peak,continuity=worst,minimum_m=low,maximum_m=high,
                  lowest_transient_outflow=minimum,tail_share_range=np.ptp(f),
                  tail_stage_range=spread,tail_closure=error,branch_fraction=fraction,
                  main_fraction=qout.mean()-fraction,reverse=bool(fraction<0 or qout.mean()<fraction))
            stages=np.mean(np.array([z for a,b,z in ring]),axis=0)
            return result,np.split(stages,[len(z0),len(z0)+len(z1)])
    raise AssertionError("missing terminal output")


def check():
    out={}
    L=[3.,2.,2.]
    for name,q,z1,z2 in [("still",0.,.160,.160),("equal",.046,.160,.160),
                          ("left",.046,.159,.161),("right",.046,.161,.159)]:
        row,profiles=settle(q,z1,z2,L,1,.009,0.)
        out[name]=row
        print(name,row["status"],row.get("branch_fraction"),row.get("reason"))
    if all(v["status"]=="steady" for v in out.values()):
        out["passed"]=bool(abs(out["still"]["branch_fraction"])<1.e-7
            and abs(out["equal"]["branch_fraction"]-.5)<1.e-5
            and abs(out["left"]["branch_fraction"]-out["right"]["main_fraction"])<1e-7
            and out["left"]["branch_fraction"]<.5<out["right"]["branch_fraction"])
    else:out["passed"]=False
    save("flume-null.json",out)
    print("All null checks",out["passed"])


def interval(f):
    def estimate(a,b):
        return a*f/(a*f+b*(1-f))
    return estimate(.97,1.03)-.0005,estimate(1.03,.97)+.0005


def evaluate(c,r,profiles,L,pos):
    obs=BLOCKS[c]
    sites=obs["sections"]
    f=obs["fraction"]
    a,b=interval(f)
    z={}
    for j,(k,d) in enumerate(pos):
        if j in (3,9):continue
        x=profiles[k]
        pred=float(np.interp(d,np.linspace(0,L[k],len(x)),x))
        true=sites[j]["mean_m"]
        e=pred-true
        z[str(j)]=dict(axis=sites[j]["at"],coord=sites[j]["coord"],modeled_m=pred,measured_m=true,
                   error_mm=1000*e,beyond_scatter=bool(abs(e)>sites[j]["span_m"]+.000405))
    trough=[s for s in z.values() if s["axis"]=="y"]
    v=r["branch_fraction"]
    r["test"]=dict(physical=r["status"]=="steady" and not r["reverse"],target=f,
              predicted=v,fraction_window=[a,b],in_window=a<=v<=b,error_points=100*(v-f),
              relative_pct=100*(v/f-1),equal_points=100*(.5-f),upstream_mm=z["0"]["error_mm"],
              stage_rmse_mm=np.sqrt(np.mean([s["error_mm"]**2 for s in z.values()])),
              modeled_trough_mm=1e3*min(s["modeled_m"] for s in trough),
              measured_trough_mm=1e3*min(s["measured_m"] for s in trough),
              locations=z)


def execute(c):
    # A failed null test bars advancement, but preserves the diagnostic runs.
    guard=json.loads((HERE/"flume-null.json").read_bytes())
    assert guard["still"]["status"]==guard["equal"]["status"]=="steady"
    s=BLOCKS[c]["sections"]
    L,pos=locations(c)
    all_rows={}
    for label,(scale,n,inflow,field) in SCENARIOS.items():
        group=all_rows[label]={}
        for option,K in LOSSES.items():
            q=BLOCKS[c]["total_m3s"]*inflow
            r,p=settle(q,s[3][field],s[9][field],L,scale,n,K)
            if p is not None:evaluate(c,r,p,L,pos)
            group[option]=r
        print(c,label,[(v["status"],round(v.get("branch_fraction",-99),4))
              for v in group.values()],flush=True)
    save("flume-one-"+c+".json",all_rows)


def compare():
    groups={c:json.loads((HERE/("flume-one-"+c+".json")).read_bytes()) for c in BLOCKS}
    guard=json.loads((HERE/"flume-null.json").read_bytes())["passed"]
    out=dict(source=sha(DATA),controls=guard,aggregate={},resolution={},admission={})
    for label in SCENARIOS:
        r=out["aggregate"][label]={}
        for option in LOSSES:
            trials={c:d[label][option] for c,d in groups.items()}
            valid=[v["test"] for v in trials.values() if v.get("test",{}).get("physical",False)]
            row=r[option]=dict(physical=len(valid),in_window=sum(v["in_window"] for v in valid),
                  reverse=sum(v.get("reverse",False) for v in trials.values()))
            if len(valid)==3:
                row.update(mean_points=np.mean([abs(v["error_points"]) for v in valid]),
                        stage_mm=np.mean([v["stage_rmse_mm"] for v in valid]),
                        equal_mean_points=np.mean([abs(v["equal_points"]) for v in valid]))
    for option in LOSSES:
        mesh=out["resolution"][option]={}
        for c,d in groups.items():
            x,y=d["reference"][option],d["fine"][option]
            if all(v.get("test",{}).get("physical",False) for v in (x,y)):
                mesh[c]=100*abs(x["branch_fraction"]-y["branch_fraction"])
        enough=len(mesh)==3 and max(mesh.values())<.5
        compare_ok={}
        for label in ("reference","fine","smooth","rough"):
            def test(value):
                return value.get("test",{})
            z=[(test(d[label][option]),test(d[label]["level"])) for d in groups.values()]
            if not all(b.get("physical",False) and a.get("physical",False) for a,b in z):
                compare_ok[label]=None
                continue
            wins=sum(abs(v["error_points"])<abs(w["error_points"]) and
                     v["stage_rmse_mm"]<w["stage_rmse_mm"] for v,w in z)
            a=out["aggregate"][label]
            compare_ok[label]=wins>=2 and all(a[option][key]<a["level"][key] for key in ("mean_points","stage_mm"))
        in_band=out["aggregate"]["reference"][option]["in_window"]==3
        out["admission"][option]=dict(mesh=enough,better=compare_ok,all_supported=in_band,
                                   admitted=bool(guard and enough and in_band and all(compare_ok.values())))
    print(out["aggregate"]["reference"],out["admission"])
    save("flume-one-summary.json",out)


if __name__=="__main__":
    key=sys.argv[1]
    if key=="controls":check()
    elif key=="compare":compare()
    else:execute(key)
