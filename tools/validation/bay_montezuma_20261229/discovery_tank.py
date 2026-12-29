"""A pressure-only field reconstruction. The measured interior stays out of the solver."""
import json
from pathlib import Path as Path
import resource
import subprocess
import sys
import time
import numpy as np

from marsh import HERE,MC,sha,save,clock
from discovery_fetch import ROOT
from gate_clock import fit,OMEGA

WORK=MC/"discovery/tank"
EXE=WORK/"moving-water"
SRC=HERE/"discovery_tank.rs"
CASES=("oct03","aug19","nov02","sep03","oct18","nov19")
BANDS={"whole":(24.,336.),"five":(24.,120.),"week2":(168.,336.),
       "hourly":(24.,336.),"two_days":(48.,336.)}
FT=.3048
INDEX=("gross_m3","input_m3","dissipation_m4","exterior_work_m4","mechanical_m4",
       "numerical_loss_m4","relative","residual_max_m3","worst_iter","sum_iter",
       "in_e_m3","out_e_m3","in_w_m3","out_w_m3","minimum_m3","peak_m3s")
CONFIG={"primary":(30,0,0.),"fine":(15,0,0.),"coarse":(60,0,0.),
        "lead5":(30,-300,0.),"lag5":(30,300,0.),"lead10":(30,-600,0.),"lag10":(30,600,0.),
        "high":(30,0,.15),"low":(30,0,-.15)}


def read(name):
    return json.loads((HERE/name).read_bytes())


def build():
    assert WORK.resolve().is_relative_to(MC.resolve())
    WORK.mkdir(exist_ok=True)
    commands=[]
    for test in (True,False):
        target=WORK/"test" if test else EXE
        cmd=["rustc","--edition","2021","-C","codegen-units=1","-O"]
        if test:cmd.append("--test")
        cmd.extend([SRC.name,"-o",str(target)])
        commands.append([*cmd[:-1],"WORK/"+target.name])
        subprocess.run(cmd,cwd=HERE,check=True)
        if test:
            report=subprocess.check_output([str(target),"--test-threads=1"],text=True)
            assert "3 passed" in report
    receipt=dict(commands=commands,source=sha(SRC),binary=sha(EXE),tests=report.splitlines(),
             version=subprocess.check_output(["rustc","--version"],text=True).strip())
    save("discovery-tank-build.json",receipt)
    print(receipt["binary"],flush=True)


def fixed():
    site=read("discovery-gauge-support.json")
    source=read("node-197-geometry.json")
    area=source["sources"]["aug19"]["pool_elevation_ft_area_acres"]
    assert area==source["sources"]["nov19"]["pool_elevation_ft_area_acres"]
    table=np.array(area)*[FT,43560*FT**2]
    inner=np.asarray(site["sites"]["DBD"]["utm"])
    lengths={}
    for s in ("east","west"):
        g=source["traces"][s]
        d=g["trials"]["center"]["length"]
        extra=np.linalg.norm(g["utm_m"][-1]-inner)
        lengths[s]=dict(line=d,lower_bound=extra,composite=d+extra/3.)
    variants={"archive":[0.,0.,1.,0.,1.],"open":[0.,0.,1.,1.,1.],"total":[0.,0.,1.,.5,.5]}
    for k,ebb in (("open",1.),("total",.5)):
        for h in ("line","composite"):
            for a in (1.,1.5,2.):
                label=k+"_"+h+"_"+("%g"%a)
                variants[label]=[lengths["east"][h],lengths["west"][h],a,ebb,ebb]
    size=len(variants)*len(CONFIG)
    assert size==135
    return site,dict(length=lengths,variants=variants,config=CONFIG,table_m_m2=table.tolist())


def verify(site,c):
    file=ROOT/(c+"-checked.npz")
    assert sha(file)==site["sources"][c]["digest"]
    with np.load(file) as raw:
        t,h,y=raw["t"],raw["DBI"],raw["DBD"]
    start,end=clock(c)
    assert t[0]==start+900 and t[-1]==end
    ok=np.flatnonzero(np.isfinite(h))
    assert ok[0]==0 and (np.diff(ok)==1).all() and len(t)-len(ok)<=1
    return t[ok],h[ok],y[ok],(t[ok]-start)/3600.


def simulate(case,t,h,layout):
    labels=[(arm,q) for arm in layout["variants"] for q in CONFIG]
    curves=layout["table_m_m2"]
    words=[len(curves),*np.ravel(curves),len(t),*h*FT,len(labels)]
    for a,s in labels:
        words.extend([*CONFIG[s],*layout["variants"][a]])
    block=(" ".join(map(str,words))+"\n").encode("ascii")
    def cpu():
        r=resource.getrusage(resource.RUSAGE_CHILDREN)
        return r.ru_utime+r.ru_stime
    a=time.perf_counter()
    b=cpu()
    p=subprocess.run([str(EXE)],input=block,capture_output=True,timeout=180)
    runtime=dict(cpu=cpu()-b,elapsed=time.perf_counter()-a)
    if p.returncode:raise RuntimeError(p.stderr.decode())
    rows=np.frombuffer(p.stdout,dtype="<f8").reshape(len(labels),len(t)*3+len(INDEX))
    assert np.isfinite(rows).all()
    level={}
    checks={}
    for i,(arm,q) in enumerate(labels):
        trace=rows[i,:len(t)*3].reshape(-1,3)
        v=level[arm,q]=trace[:,0]/FT
        assert abs(v[0]-h[0])<1.e-9
        r=checks.setdefault(arm,{})[q]=dict(zip(INDEX,rows[i,len(t)*3:]))
        r["valid"]=bool(r["relative"]<1.e-6 and r["minimum_m3"]>=0 and r["numerical_loss_m4"]>=-.001
                       and r["dissipation_m4"]>=0. and r["peak_m3s"]>0)
        if arm=="archive":assert r["out_e_m3"]==0.
    for arm in layout["variants"]:
        primary=level[arm,"primary"]
        for alt in ("fine","coarse"):
            diff=1000.*FT*(primary-level[arm,alt])
            checks[arm][alt]["rms_delta_mm"]=float(np.sqrt(np.mean(diff**2)))
        checks[arm]["converged"]=checks[arm]["fine"]["rms_delta_mm"]<=1.
    out=WORK/(case+"-traces.npz")
    np.savez_compressed(out,t=t,labels=labels,rows=rows)
    return level,dict(checks=checks,timing=runtime,digest=sha(out))


def analyze(t,h,o,v,x,baseline):
    # Joint finite support has already been checked, no observation values are dropped here.
    d=v-o
    e=d-np.mean(d)
    old=baseline-o
    new=x-o
    def trimmed(reference):
        r=reference-reference.mean()
        k=np.argmax(abs(e*e-r*r))
        return dict(skip=int(t[k]),gain=np.std(np.delete(r,k))-np.std(np.delete(e,k)))
    f=fit(t,o)
    a=fit(t,v)
    b=fit(t,h)
    def phase(u,ref):
        return np.angle(np.exp(1j*(u["phase"]-ref["phase"])))*60/OMEGA[0]
    return dict(n=len(o),rmse=np.std(e),mae=np.abs(e).mean(),bias=d.mean(),
                raw=np.mean(d*d)**.5,peak=np.max(abs(e)),lag=phase(a,f),
                measured_lag=phase(f,b),inlet_lag=phase(a,b),
                measured_amplitude=f["amplitude_ft"],amplitude=a["amplitude_ft"],
                measured_ratio=f["amplitude_ft"]/b["amplitude_ft"],
                ratio=a["amplitude_ft"]/b["amplitude_ft"],
                without_peak=trimmed(old),without_peak_static=trimmed(new))


def quantify(case,site,layout):
    t,h,y,hours=verify(site,case)
    levels,receipt=simulate(case,t,h,layout)
    variants=list(layout["variants"])
    result={}
    for band,(a,b) in BANDS.items():
        keep=np.isfinite(y)&(hours>a)&(hours<=b)
        if band=="hourly":keep&=(t%3600==0)
        if keep.sum()<400 and band!="hourly":
            result[band]={"usable":False,"n":keep.sum()}
            continue
        data={}
        for z in CONFIG if band=="whole" else ("primary",):
            record={}
            for k in ["direct",*variants]:
                m=h if k=="direct" else levels[k,z]
                base="archive" if k=="direct" else k.split("_")[0]
                record[k]=analyze(t[keep],h[keep],y[keep],m[keep],levels[base,z][keep],levels["archive",z][keep])
            data[z]=record
        result[band]=dict(usable=True,n=keep.sum(),items=data)
    return result,receipt


def summary(scores,arm,reference,tag,band):
    pairs=[(c,r[band]["items"][tag]) for c,r in scores.items() if r[band]["usable"]]
    if not pairs:return {}
    def rmse(k):return np.array([r[k]["rmse"] for c,r in pairs])
    def center(k,w):return np.mean([r[k][w] for c,r in pairs])
    def median(k,w):
        return np.median([abs(r[k][w]-(r[k]["measured_amplitude"] if w=="amplitude" else 0.)) for c,r in pairs])
    x,b=rmse(arm),rmse(reference)
    drop=x<b
    val=dict(own=x.mean(),ref=b.mean(),rmse_gain=b.mean()-x.mean(),ratio=x.mean()/b.mean(),
           mae=center(arm,"mae"),ref_mae=center(reference,"mae"),
           wins=int(drop.sum()),n=len(drop),later_wins=sum(flag for (c,r),flag in zip(pairs,drop) if c!="oct03"),
           max_loss_pct=(np.max(x/b)-1)*100.,phase=median(arm,"lag"),ref_phase=median(reference,"lag"),
           amp_error=median(arm,"amplitude"),ref_amp_error=median(reference,"amplitude"),
           ratio_tide=center(arm,"ratio"),measured_ratio=center(arm,"measured_ratio"),
           measured_lag=center(arm,"measured_lag"),inlet_lag=center(arm,"inlet_lag"))
    label="without_peak" if reference=="archive" else "without_peak_static"
    val["trimmed_gain"]=np.mean([r[arm][label]["gain"] for c,r in pairs])
    return val


def decide(scores,ledgers,layout):
    def trial(arm,ref):
        d={k:summary(scores,arm,ref,k,"whole") for k in CONFIG}
        bands={k:summary(scores,arm,ref,"primary",k) for k in BANDS if k!="whole"}
        r=d["primary"]
        counter=bool(r["ratio"]<=.99 and r["mae"]<r["ref_mae"] and r["wins"]>3
               and r["later_wins"]>=3 and r["phase"]<r["ref_phase"] and r["amp_error"]<r["ref_amp_error"])
        adverse=any(x["max_loss_pct"]>5. for x in [r,bands["five"],bands["week2"]] if x)
        sign=bool(r["trimmed_gain"]>0. and all(x["rmse_gain"]>0. for x in [*d.values(),*bands.values()] if x))
        return dict(reference=ref,sensitivity=d,bands=bands,main=counter,no_veto=not adverse,
                    sign=sign,passed=bool(counter and not adverse and sign))
    result={}
    for arm in ["direct",*layout["variants"]]:
        if arm=="direct":refs=["archive"]
        else:refs=sorted(set(["archive",arm.split("_")[0]]))
        checks={a:trial(arm,a) for a in refs}
        numeric=arm=="direct" or all(v["checks"][arm]["converged"] and
            all(v["checks"][arm][x]["valid"] for x in CONFIG) for v in ledgers.values())
        result[arm]=dict(valid=numeric,tests=checks,passed=numeric and all(p["passed"] for p in checks.values()))
    for arm,v in result.items():
        if "_" not in arm:continue
        related=[name for name in result if name.startswith(arm.rsplit("_",1)[0]+"_")]
        v["all_areas"]=all(all(r["sensitivity"]["primary"]["rmse_gain"]>0
                        for r in result[k]["tests"].values()) for k in related)
        v["eligible"]=bool(v["all_areas"] and v["passed"])
    return result


def run():
    receipt=read("discovery-tank-build.json")
    assert receipt["source"]==sha(SRC) and receipt["binary"]==sha(EXE)
    sources,layout=fixed()
    scores={}
    ledgers={}
    for c in CASES:
        scores[c],ledgers[c]=quantify(c,sources,layout)
        print(c,ledgers[c]["timing"])
    assessment=decide(scores,ledgers,layout)
    for name,a in assessment.items():
        d=a["tests"]["archive"]["sensitivity"]["primary"]
        print(name,round(d["own"],4),round(d["phase"],2),round(d["ratio_tide"],4),
              round(d["max_loss_pct"],2),a["valid"],a.get("eligible"))
    save("discovery-tank-cases.json",scores)
    save("discovery-tank-budgets.json",ledgers)
    save("discovery-tank-review.json",dict(settings=layout,source=sha(HERE/"discovery-gauge-support.json"),
         cases=sha(HERE/"discovery-tank-cases.json"),budgets=sha(HERE/"discovery-tank-budgets.json"),
         summary=assessment))


if __name__=="__main__":
    if sys.argv[1]=="build":build()
    else:run()
