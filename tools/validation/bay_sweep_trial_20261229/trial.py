"""Check the sealed response-model forecasts, real clocks and fixed call counts."""
from pathlib import Path
import json
import subprocess
import numpy as np
import pandas as pd
from issue import samples, stamp, sealed
from ranking import strength, best, velocity, events, valid, code
from comparison import ranks, comparisons
from vector import prediction


def issue_calls(t,x,start,p):
    # No access to the verification profiles or their sampling times.
    train=t<start-7*1440
    fit,_=prediction(t[train],x[train],t[~train],["interact"])
    e=(x[~train,:,0]-fit["interact"][:,:,0])[valid(x)[~train]]
    assert len(e)>=.8*7*240
    z=p["interact"][::6,:,0]
    data={}
    for cm in (1,2,4):
        c=cm/100
        ctrl=code(p["joint"][::6,:,0],c)
        count=(ctrl!=0).sum()
        pr=[]
        ex=[]
        for j in range(0,len(z),96):
            s=strength(z[j:j+96,None,:]+e)
            pr.append((s>=c).mean(1))
            ex.append(np.maximum(s-c,0.).mean(1))
        for method,a in dict(joint=ctrl,interact=code(z,c),
                             margin=best(strength(z),count,False),
                             chance=best(np.concatenate(pr),count),
                             excess=best(np.concatenate(ex),count)).items():
            data[str(cm)+"_"+method]=a
    return data


def alert(meta,at,y,s,data,rows,support):
    n=14*240
    ix=(at-s)//6
    assert ix.min()>=0 and ix.max()<n
    ok=valid(y)
    unique=ok&(np.bincount(ix,minlength=n)[ix]==1)
    support.append(dict(**meta,n=ok.sum(),dropped=ok.sum()-unique.sum(),
                        retained=unique.sum(),offset=((at-s)%6).max()))
    if unique.sum()<.8*n:
        return
    for key,q in data.items():
        cut,method=key.split("_")
        c=int(cut)
        a=code(y[:,:,0],c/100)
        pair=(a[1:]==a[:-1])&(np.diff(at)==6)&unique[1:]&unique[:-1]
        kept=(np.r_[pair,False]|np.r_[False,pair])
        forecast=q[ix[unique]]
        for subset,b in [("single",a),("adjacent",np.where(kept,a,0))]:
            rows.append(dict(**meta,definition=subset,cm=c,method=method,
                             issued=(q!=0).sum(),retained=(forecast!=0).sum(),
                             n=len(forecast),**events(b[unique],forecast)))


def main():
    from seal import profile,CASES
    subprocess.run(["sha256sum","-c","--quiet","sealed.sha256"],check=True)
    proof=json.loads(Path("predictions.json").read_bytes())
    passed=set(pd.read_csv("coverage.csv").query('status=="scored"').site)
    results=([],[],[])
    rows=[]
    support=[]
    for m in json.loads(Path("histories.json").read_bytes()):
        site=m["site"]
        if site not in passed:
            continue
        group="bay" if site.startswith("SFB") else "external"
        meta=dict(dataset=group,site=site,campaign=site[:5],month=m["issue"][:10])
        s=stamp(m["start"])+28*1440
        target=samples(m,True)
        at=target[0]
        original=profile(target,"primary")
        all_p=sealed(site,"primary",proof)
        controls={k:v[at-s] for k,v in all_p.items() if v.ndim==3}
        choices=sealed(site,"calls",proof)
        alert(meta,at,original,s,choices,rows,support)
        velocity(meta|dict(view="primary"),6,s,at,original,controls,results)
        for key in CASES:
            if key=="primary" or key not in proof[site]:
                continue
            y=profile(target,key)
            common=valid(y)&valid(original)
            if common.sum()<.8*14*240:
                continue
            alt=sealed(site,key,proof)
            for view,obs,f in [(key,y,alt),("base_"+key,original,all_p)]:
                v=obs.copy()
                v[~common]=np.nan
                p={k:f[k][at-s] for k in ("joint","interact")}
                velocity(meta|dict(view=view),6,s,at,v,p,results)
    summary,daily,signs=map(pd.DataFrame,results)
    scores=[]
    fields=["rmse","vector","first5","first5_vector","final","final_vector","week2","mean","shear"]
    for key,part in summary.groupby("view"):
        ctrl="interact" if key=="primary" else "joint"
        z=comparisons(part,ctrl,fields)
        scores.append(z.assign(view=key,control=ctrl))
        if key=="primary":
            scores.append(comparisons(part,"joint",fields).assign(view=key,control="joint"))
    rec=pd.DataFrame(rows)
    ranking=pd.concat([ranks(g).assign(definition=key) for key,g in rec.groupby("definition")])
    for name,d in zip(["trial","day","sign","alarm","clock","alarm-check","test"],
                      [summary,daily,signs,rec,pd.DataFrame(support),ranking,pd.concat(scores)]):
        d.to_csv(name+".csv",index=False,float_format="%.12g")


if __name__=="__main__":
    main()
