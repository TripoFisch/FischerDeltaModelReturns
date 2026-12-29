"""Where do predictions disagree? No comparison with field measurements."""
import json
import sys
import numpy as np

from marsh import MC,HERE,clock,sha,save


def compare(t,labels,base,y,issue):
    t=np.asarray(t)
    assert t[0]>issue and np.isfinite(y).all() and np.isfinite(base).all()
    assert y.shape==base.shape and y.shape==(len(t),len(labels))
    out=[]
    for label,b,v in zip(labels,base.T,y.T):
        diff=v.astype(float)-b
        peak=int(np.argmax(abs(diff)))
        def first(n):
            when=np.flatnonzero(abs(diff)>n)
            return (t[when[0]]-issue)/3600 if len(when) else None
        daily=[float(np.max(abs(diff[(t>start)&(t<=start+86400)]))) for start in range(issue,int(t[-1]),86400)]
        out.append(dict(site=label,peak_difference=diff[peak],peak_hour=(t[peak]-issue)/3600,
                   first_peak_hour=[first(tol) for tol in (1.e-5,.1,1.,10.)],
                   rms=np.sqrt(np.mean(diff**2)),daily=daily))
    return sorted(out,key=lambda r:-abs(r["peak_difference"]))


def inspect(c,arm):
    issue,end=clock(c)
    k=c+"-"+arm
    file=HERE/(k+"-trace.json")
    p=json.loads(file.read_bytes())
    fresh=MC/(k+".npz")
    ext=MC/(k+"-western.npz")
    base=MC/(c+"-base.npz")
    ob=MC/"western"/(c+"-base-frozen.npz")
    assert p["forecast"]==sha(fresh) and p["western_sha"]==sha(ext)
    with np.load(base) as x,np.load(fresh) as y,np.load(ext) as u,np.load(ob) as v:
        t=x["t"]
        assert t[-1]==end and np.all(np.diff(t)==900)
        for z in (y,u,v):np.testing.assert_array_equal(z["t"],t)
        names=[row[0] for row in p["points"]]
        standard=compare(t,p["labels"],x["y"],y["y"],issue)
        ec=compare(t,names,v["ec"],u["ec"],issue)
        levels=compare(t,names+["CSE"],v["own"],u["own"],issue)
        data=dict(standard=standard,western=ec,stage=levels,n=len(t),trace=sha(file),baseline=sha(base),
                  other=sha(ob),first_tolerance=[1.e-5,.1,1.,10.])
        np.testing.assert_allclose(abs(standard[0]["peak_difference"]),p["old_ec_peak"])
        save(k+"-differences.json",data)
        for r in standard[:5]+ec[:2]+levels[:2]:
            print(r["site"],r["peak_difference"],r["peak_hour"],r["first_peak_hour"])


if __name__=="__main__":inspect(*sys.argv[1:])
