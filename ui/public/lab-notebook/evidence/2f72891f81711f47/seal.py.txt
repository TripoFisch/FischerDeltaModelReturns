"""Save every target minute before any target profile is requested."""
from pathlib import Path
import json
import hashlib
import numpy as np
import download
from issue import metadata, samples, stamp, digest
from vector import readings, prediction, matrix
from retrieve import setup

CASES = {"primary":0, "inner":0, "plus":10, "minus":-10}
METHODS = ["joint", "spin", "accelerate", "rate_orbit", "interact"]


def covered(a,start,end):
    return a is not None and a[3]-start<6 and end-a[4]<=6 and abs(len(a[0])-(end-start)//6)<=1


def profile(a,label):
    t,s,d = a[:3]
    return readings(s,d,label=="inner",CASES[label])


def predict(t,x,at):
    # The frozen routine computes several auxiliary fits together.
    all_fits,cond=prediction(t,x,at,METHODS+["orbit","vector"])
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


def main():
    setup()
    out=Path("frozen")
    out.mkdir(exist_ok=True)
    records=[]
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
            counts=[int(ok[(t>=first+i*1440)&(t<first+(i+14)*1440)].sum()) for i in (0,14)]
            m["counts"][label]=counts
            if min(counts)<.8*14*240:
                continue
            at=issue+np.arange(1440*14)
            values,cond=predict(t,x,at)
            m["condition"][label]=cond
            proof.setdefault(site,{})[label]=digest(values)
            target=out/(site+"-"+label+".npz")
            if target.exists():
                with np.load(target) as z:
                    assert digest(dict(z))==digest(values)
            else:
                np.savez(target,**values)
            m["status"]="sealed"
        print(site,m["status"],m["counts"],flush=True)
    for key,value in [("histories",records),("predictions",proof)]:
        f=Path(key+".json")
        if f.exists():
            assert json.loads(f.read_bytes())==value
        else:
            f.write_text(json.dumps(value,indent=2,sort_keys=True)+"\n")
    # Preserve hashes of the distinct historical inputs separately from later receipts.
    files={k:v["sha256"] for k,v in download.receipts().items() if not k.endswith(("-4.json","-5.json"))}
    Path("before.json").write_text(json.dumps(files,sort_keys=True,indent=2)+"\n")
    names=["retrieve.py","seal.py","judge.py","screen.json","before.json","histories.json","predictions.json","../tidal-vector/vector.py"]
    lines=[hashlib.sha256(Path(k).read_bytes()).hexdigest()+"  "+k for k in names]
    result="\n".join(lines)+"\n"
    if Path("sealed.sha256").exists():
        assert Path("sealed.sha256").read_text()==result
    else:
        Path("sealed.sha256").write_text(result)


if __name__=="__main__":
    main()
