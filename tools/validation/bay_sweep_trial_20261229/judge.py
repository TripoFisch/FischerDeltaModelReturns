"""Check sealed forecasts. Preserve failed screens and missing paired samples."""
from pathlib import Path
import json
import subprocess
import numpy as np
import pandas as pd
import download
from issue import samples, stamp, sealed
from seal import profile, covered, CASES, label as direction
from vector import norm


def rms(y):
    return float(np.sqrt(np.mean(y**2)))


def spans(at,issue,mask):
    day=1+(at-issue)//1440
    yield "two_weeks",mask
    if (mask&(day<=5)).sum()>=5*192:
        yield "first_five",mask&(day<=5)
    for i in range(1,15):
        w=mask&(day==i)
        if w.sum()>=192:
            yield f"day{i:02d}",w


def evaluate(info,p,y,mask,summary,events,cm):
    x=y[mask,:,0]
    actual=direction(x,cm/100)
    known=actual!=0
    obs=np.eye(3)[actual+1]
    predictions={k[:-1]:v[mask] for k,v in p.items() if k.endswith(str(cm))}
    predictions["never"]=np.broadcast_to([0.,1.,0.],(len(x),3))
    for k,v in p.items():
        if v.ndim==3:
            predictions[k]=np.eye(3)[direction(v[mask,:,0],cm/100)+1]
    for k,f in predictions.items():
        assert np.isfinite(f).all() and f.min()>=-1e-14 and abs(f.sum(1)-1).max()<1e-12
        a=np.argmax(f,1)-1
        a[(f==f.max(1)[:,None]).sum(1)>1]=0
        row=dict(**info,method=k,cm=cm,n=len(x),actual=int(known.sum()),
                 hits=((a==actual)&known).sum(),missed=((a==0)&known).sum(),
                 false=((a!=actual)&(a!=0)).sum(),wrong=((a==-actual)&known).sum(),
                 expected=(1.-f[:,1]).sum(),brier=((f-obs)**2).sum(1).mean())
        assert row["hits"]+row["missed"]+row["wrong"]==row["actual"]
        summary.append(row)
        if k=="paired" and cm==2 and info["span"]=="two_weeks":
            chance=1.-f[:,1]
            bin_id=np.searchsorted([.01,.025,.05,.1,.2,.4,.6,.8,.95],chance,side="right")
            for b in np.unique(bin_id):
                i=bin_id==b
                events.append(dict(**info,bin=b,n=i.sum(),observed=known[i].sum(),expected=chance[i].sum()))


def examine(group,site,issue,at,label,p,y,ok,out):
    vel,results,bins,ranges=out
    for span,mask in spans(at,issue,ok):
        info=dict(group=group,campaign=site[:5],site=site,view=label,span=span)
        for k,v in p.items():
            if v.ndim==3:
                d=v[mask]-y[mask]
                vel.append(dict(**info,method=k,n=len(d),axial=rms(d[:,:,0]),vector=rms(norm(d))))
        x=y[mask,:,0]
        a,b=p["low"][mask],p["high"][mask]
        inside=(x>=a)&(x<=b)
        loss=b-a+20.*(np.maximum(a-x,0)+np.maximum(x-b,0))
        ranges.append(dict(**info,n=len(x),coverage=inside.mean(),both=inside.all(1).mean(),
                           lower=inside[:,0].mean(),upper=inside[:,1].mean(),
                           width=(b-a).mean(),interval=loss.mean()))
        for cm in ([1,2,4] if label=="primary" else [2]):
            evaluate(info,p,y,mask,results,bins,cm)


def main():
    subprocess.run(["sha256sum","-c","--quiet","sealed.sha256"],check=True)
    history=json.loads(Path("before.json").read_bytes())
    for f,h in history.items():
        assert download.sha(Path("raw")/f)==h
    proof=json.loads(Path("predictions.json").read_bytes())
    coverage=[]
    out=([],[],[],[])
    for m in json.loads(Path("histories.json").read_bytes()):
        site=m["site"]
        rec=dict(site=site,name=m["location"],issue=m["issue"],status=m["status"])
        coverage.append(rec)
        if site not in proof:
            continue
        issue=stamp(m["start"])+28*1440
        a=samples(m,True)
        rec["status"]="target bounds"
        if not covered(a,issue,issue+14*1440):
            continue
        at=a[0]
        assert ((at>=issue)&(at<issue+14*1440)).all()
        rec.update(slots=len(at),status="insufficient target support")
        group="bay" if site.startswith("SFB") else "external"
        values={}
        for label in CASES:
            if label not in proof[site]:
                continue
            y=profile(a,label)
            ok=np.isfinite(y).all((1,2))
            rec[label]=int(ok.sum())
            if ok.sum()<.8*14*240:
                continue
            p={k:v[at-issue] for k,v in sealed(site,label,proof).items()}
            values[label]=(p,y,ok)
            if label=="primary":
                rec["status"]="scored"
                examine(group,site,issue,at,label,p,y,ok,out)
        if "primary" not in values:
            continue
        orig,obs,base=values["primary"]
        for label,(p,y,ok) in values.items():
            if label=="primary":
                continue
            common=ok&base
            rec["both_"+label]=int(common.sum())
            if common.sum()>=.8*14*240:
                examine(group,site,issue,at,"base_"+label,orig,obs,common,out)
                examine(group,site,issue,at,label,p,y,common,out)
    pd.DataFrame(coverage).to_csv("coverage.csv",index=False)
    for filename,rows in zip(("velocity","opposition","reliability","ranges"),out):
        pd.DataFrame(rows).to_csv(filename+".csv",index=False)


if __name__=="__main__":
    main()
