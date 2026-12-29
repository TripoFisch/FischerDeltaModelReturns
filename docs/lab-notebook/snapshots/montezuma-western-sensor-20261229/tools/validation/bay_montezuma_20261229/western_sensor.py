"""Predeclared post-trial instrument and cross-site sensitivity check."""
from collections import Counter
from itertools import groupby
import json

import numpy as np
from fdmr_adapters.cdec import to_utc
from marsh import HERE,CASES,MC,clock,save,utc
from fetch_western_holdout import SITES,FOLDER,verify
from western_freeze import ARMS,POSITIONS
from western_score import observations


def investigate(c,s,t,info,y,ref,z,other):
    ec=info["E"]["ec"]
    candidates=[]
    flat=[]
    raw=json.loads((FOLDER/(c+"-check-E.json")).read_bytes())
    flags={(to_utc(r["date"]),r["SENSOR_NUM"]):r["dataFlag"] for r in raw if r["stationId"]==s}
    def window(i):
        v=dict(t=utc(t[i]),stage_ft=y[i],stage_flag=flags.get((t[i],1)),ec_flag=flags.get((t[i],100)))
        for key,x in {"ec":ec,"neighbor_ft":other,"CSE_ft":ref,"hourly_stage_ft":info["H"]["stage"],
                      "hourly_ec":info["H"]["ec"],"modeled_ft":z}.items():
            if np.isfinite(x[i]):v[key]=x[i]
        return v
    longest=0
    for u,g in groupby(range(len(y)),key=lambda j:y[j]):
        ix=list(g)
        if not np.isfinite(u):continue
        longest=max(longest,len(ix))
        if u!=0 and len(ix)>=9:flat.append([window(ix[0]),window(ix[-1]),len(ix)])
    for i in np.where(abs(np.diff(y))>1)[0]+1:
        end=None
        for j in range(i+1,min(i+5,len(y))):
            if abs(y[j]-y[i-1])<=.5:
                end=j
                break
        record=dict(jump_ft=y[i]-y[i-1],return_within_hour=end is not None,
                    segment=[window(k) for k in range(i-1,min(i+5,len(y)))])
        if i>=96 and len(y)-i>=96:
            for name,x in (("neighbor",other),("CSE",ref)):
                a=(y-x)[i-96:i]
                b=(y-x)[i:i+96]
                if np.isfinite(a+b).all():record[name]=[np.median(a),np.median(b)]
        candidates.append(record)
    daily=[]
    for i in range(0,len(y),96):
        row={"from":utc(t[i])}
        for lab,x in (("CSE",ref),("other",other),("base",z)):
            a=(y-x)[i:i+96]
            a=a[np.isfinite(a)]
            if len(a):
                med=np.median(a)
                row[lab]=[len(a),med,np.median(abs(a-med))]
        daily.append(row)
    worst=int(np.nanargmax(abs(y-z)))
    v=y[np.isfinite(y)]
    return dict(lo=v.min(),hi=v.max(),peak=window(worst),longest=longest,plateaux=flat,jumps=candidates,daily=daily)


def perturb(data,c,logs):
    issue,end=clock(c)
    t=np.arange(issue+900,end+1,900)
    with np.load(MC/(c+"-checked.npz")) as f:
        np.testing.assert_array_equal(f["t"][1:],t)
        ref=f["CSE1"][1:]
    info=[observations(c,s,t,logs)[0] for s in SITES]
    y=[d["E"]["stage"] for d in info]
    pred={}
    for a in ARMS:
        with np.load(FOLDER/(c+"-"+a+"-frozen.npz")) as q:
            pred[a]=q["own"]
            if a=="base":pred["hydro"]=q["dsm2"]
    for i,s in enumerate(SITES):
        site=data.setdefault(c,{}).setdefault(s,{})
        site["report"]=investigate(c,s,t,info[i],y[i],ref,pred["base"][:,2*i],y[1-i])
        keep=np.isfinite(ref+y[i])
        for j,p in enumerate(POSITIONS):
            a=site[p]={}
            for k,z in pred.items():
                e=(z[:,2*i+j]-y[i])[keep]
                trimmed=np.delete(e,np.argmax(abs(e)))
                capped=np.clip(e-np.median(e),-1,1)
                a[k]=dict(n=keep.sum(),raw=np.sqrt((e*e).mean()),original=e.std(),
                          trim=trimmed.std(),robust=np.sqrt((capped*capped).mean()))
            common=np.argmax(abs((pred["base"][:,2*i+j]-y[i])[keep]))
            for k,z in pred.items():
                e=(z[:,2*i+j]-y[i])[keep]
                a[k]["same"]=np.delete(e,common).std()


def main():
    logs=json.loads((FOLDER/"verification.json").read_bytes())
    assert logs["frozen"]==verify()
    old=json.loads((HERE/"western-stage.json").read_bytes())
    data={}
    for c in CASES:
        perturb(data,c,logs)
        for s in SITES:
            for arm,d in data[c][s]["agency"].items():
                assert d["original"]==old[c]["agency"][s]["E"][arm]["demeaned_ft"]
    summary={}
    for p in POSITIONS:
        for study,key in (("all","original"),("drop","trim"),("same","same"),("capped","robust"),
                          ("omit_nov02","original")):
            rows=[data[c][s][p] for s in SITES for c in CASES if study!="omit_nov02" or c!="nov02"]
            out=summary.setdefault(p,{})[study]={}
            for a in list(ARMS)+["hydro"]:
                out[a]=dict(n=len(rows),value=np.mean([r[a][key] for r in rows]),
                           leads=sum(r[a][key]<r["hydro"][key] for r in rows))
    save("western-sensor.json",dict(summary=summary,data=data))
    for c in CASES:
        for s in SITES:
            r=data[c][s]["report"]
            print(c,s,r["lo"],r["hi"],len(r["jumps"]),r["longest"])
    print("nov02",data["nov02"]["CYG"]["report"]["peak"])


if __name__=="__main__":
    main()
