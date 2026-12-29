"""Save every target minute before any target profile is requested."""
from pathlib import Path
import json
import hashlib
import numpy as np
import download
import column
from issue import metadata, samples, stamp, digest
from vector import readings, prediction, matrix
from retrieve import setup

CASES = {"primary":0, "inner":0, "plus":10, "minus":-10}
METHODS = ["joint", "spin", "interact"]


def covered(a,start,end):
    return a is not None and a[3]-start<6 and end-a[4]<=6 and abs(len(a[0])-(end-start)//6)<=1


def profile(a,label):
    t,s,d = a[:3]
    return readings(s,d,label=="inner",CASES[label])


def predict(t,x,at):
    # The frozen routine computes several auxiliary fits together.
    all_fits,cond=prediction(t,x,at,METHODS)
    p={k:all_fits[k] for k in METHODS+["clocks"]}
    ok=np.isfinite(x).all((1,2))
    b=matrix(t-t[0])
    beta,_,rank,_=np.linalg.lstsq(b[ok],x[ok].reshape(-1,4),rcond=None)
    assert rank==b.shape[1]
    p["seven"]=(matrix(at-t[0])@beta).reshape(-1,2,2)
    if ok[-1]:
        p["hold"]=np.broadcast_to(x[-1],(len(at),2,2)).copy()
    assert all(np.isfinite(v).all() and v.shape==(len(at),2,2) for v in p.values())
    return p,cond


def label(v,cut):
    return np.where((v[...,0]>=cut)&(v[...,1]<=-cut),1,
                    np.where((v[...,1]>=cut)&(v[...,0]<=-cut),-1,0))


def frequencies(a):
    return np.stack([(a==q).mean(axis=-1) for q in (-1,0,1)],axis=-1)

def uncertainty(t,x,issue,p,primary):
    # Fit a shorter history and replay its last withheld week strictly before issue.
    train=t<issue-7*1440
    ok=np.isfinite(x).all((1,2))
    fit,cond=prediction(t[train],x[train],t[~train],["spin"])
    e=(x[~train,:,0]-fit["spin"][:,:,0])[ok[~train]]
    z=p["spin"][:,:,0]
    hi=np.median(e[:,1])
    assert len(e)>=.8*240*7 and np.isfinite(e).all()
    p["low"],p["high"]=z+np.quantile(e,[.05,.95],axis=0)[:,None,:]
    for cm in ([1,2,4] if primary else [2]):
        c=cm/100
        history=frequencies(label(x[ok,:,0],c))
        p[f"history{cm}"]=np.broadcast_to(history,(len(z),3)).copy()
        arrays={"paired":[]}
        if primary:
            arrays.update(independent=[],reflected=[])
        for i in range(0,len(z),128):
            # Tabulate exact empirical tails. Equality belongs to the event.
            a=z[i:i+128,0,None]+e[:,0]
            b=z[i:i+128,1,None]+e[:,1]
            f=a>=c
            r=a<=-c
            def chance(name,neg,pos):
                arrays[name].append(np.stack([neg,1.-neg-pos,pos],axis=1))
            def pair(name,v):
                chance(name,(r&(v>=c)).mean(1),(f&(v<=-c)).mean(1))
            pair("paired",b)
            if primary:
                chance("independent",r.mean(1)*(b>=c).mean(1),f.mean(1)*(b<=-c).mean(1))
                pair("reflected",z[i:i+128,1,None]+(2*hi-e[:,1]))
        for name,rows in arrays.items():
            p[f"{name}{cm}"]=np.concatenate(rows)
        idx=[0,len(z)//2,-1]
        exact=frequencies(label(z[idx,None,:]+e,c))
        np.testing.assert_allclose(exact,p[f"paired{cm}"][idx],rtol=0,atol=1e-14)
    return cond


def main():
    from trial import issue_calls
    setup()
    out=Path("frozen")
    out.mkdir(exist_ok=True)
    records=[]
    checks={"numerics":column.check()}
    proof={}
    for site in download.SCHEDULE:
        m=metadata(site)
        records.append(m)
        a=samples(m,False)
        first=stamp(m["start"])
        issue=first+28*1440
        assert issue==stamp(m["issue"].removesuffix("Z"))
        if not covered(a,first,issue):
            m.update(status="history bounds")
            continue
        t=a[0]
        assert max(t)<issue
        m.update(status="insufficient training support",counts={},condition={})
        for label in CASES:
            if label=="inner" and a[1].shape[1]<7:
                continue
            x=profile(a,label)
            ok=np.isfinite(x).all((1,2))
            counts=[int(ok[t<issue-7*1440].sum()),int(ok[t>=issue-7*1440].sum())]
            m["counts"][label]=counts
            if min(counts[0]/21,counts[1]/7)<.8*240:
                if label=="primary":
                    break
                continue
            at=issue+np.arange(1440*14)
            values,cond=predict(t,x,at)
            if label=="primary":
                checks[site]={}
                column.add(t,x,at,values,checks[site])
                calls=issue_calls(t,x,issue,values)
                proof.setdefault(site,{})["calls"]=digest(calls)
                alarms=out/(site+"-calls.npz")
                if alarms.exists():
                    with np.load(alarms) as z:
                        assert digest(dict(z))==digest(calls)
                else:
                    np.savez(alarms,**calls)
            m["condition"][label]=[cond,uncertainty(t,x,issue,values,label=="primary")]
            proof.setdefault(site,{})[label]=digest(values)
            target=out/(site+"-"+label+".npz")
            if target.exists():
                with np.load(target) as z:
                    assert digest(dict(z))==digest(values)
            else:
                np.savez(target,**values)
            m["status"]="sealed"
        print(site,m["status"],m["counts"],flush=True)
    for key,value in [("histories",records),("predictions",proof),("response",checks)]:
        f=Path(key+".json")
        if f.exists():
            assert json.loads(f.read_bytes())==value
        else:
            f.write_text(json.dumps(value,indent=2,sort_keys=True)+"\n")
    # Preserve hashes of the distinct historical inputs separately from later receipts.
    files={k:v["sha256"] for k,v in download.receipts().items() if not k.endswith(("-4.json","-5.json"))}
    Path("before.json").write_text(json.dumps(files,sort_keys=True,indent=2)+"\n")
    names=["column.py","response.json","trial.py","../modal-return/hybrid.csv","../modal-return/ranking.py","../modal-return/comparison.py","../modal-return/profiles.py","retrieve.py","seal.py","judge.py","screen.json","before.json","histories.json","predictions.json","../tidal-vector/vector.py","../current-transfer/issue.py","../current-transfer/download.py"]
    lines=[hashlib.sha256(Path(k).read_bytes()).hexdigest()+"  "+k for k in names]
    result="\n".join(lines)+"\n"
    if Path("sealed.sha256").exists():
        assert Path("sealed.sha256").read_text()==result
    else:
        Path("sealed.sha256").write_text(result)


if __name__=="__main__":
    main()
