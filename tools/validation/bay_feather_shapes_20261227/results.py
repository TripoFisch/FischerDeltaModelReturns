"""Merge disjoint issue groups with per-band common support."""
from pathlib import Path
import json
import numpy as np
from variations import HERE, REF, n, KEYS, H, r


def evaluate():
    prior=json.loads((n.HERE/"assessment.json").read_bytes())
    files=[Path(__file__),HERE/"variations.py",REF/"routing.py",r.FILE,REF/"matched.json",Path(n.__file__),n.HERE/"assessment.json"]
    results={}
    for p,(first,last) in n.BOUNDS.items():
        groups=[]
        checks=[]
        issues=[]
        count=4 if p=="warm" else 1
        target=[t for t in range(first+7*24*H,last,6*H) if t+H<=last]
        for i in range(count):
            file=REF/f"storage-{p}-{i}.npz"
            files.append(file)
            changed=HERE/f"feather-{p}-{i}.npz"
            files.append(changed)
            with np.load(file,allow_pickle=False) as f, np.load(changed,allow_pickle=False) as b:
                assert str(b["source"])==n.digest(file)
                groups.append(np.column_stack((f["rows"],b["trial"])))
                checks.append(b["checks"])
                np.testing.assert_array_equal(f["checks"][:,0],b["checks"][:,0])
                assert np.array_equal(f["issues"],target[i::count])
                issues.extend(f["issues"].tolist())
        rows=np.vstack(groups)
        stats=np.vstack(checks)
        assert len(set(issues))==len(target)==len(issues)
        assert len(stats)==prior["periods"][p]["panels"]["tributaries"]["used"]
        assert len(np.unique(stats[:,0]))==len(stats)
        t,h,first_transit,y=rows.T[:4]
        q=dict(zip(KEYS,rows.T[4:],strict=True))
        control=n.rolling.summarize({k:q[k] for k in KEYS[:3]},y,h>0,t)
        old=prior["periods"][p]["panels"]["tributaries"]["bands"]["all"]
        assert control["paired"]==old["paired"]
        for k in KEYS[:3]:
            ref=old["methods"]["all" if k=="translated" else k]
            assert abs(control["methods"][k]["rms"]-ref["rms"])<1e-6
        prior_trials=n.rolling.summarize({k:q[k] for k in KEYS[:5]},y,h>0,t)
        performance=json.loads((REF/"matched.json").read_bytes())["periods"][p]["bands"]["all"]
        assert prior_trials["paired"]==performance["paired"]
        for k in KEYS[:5]:
            assert abs(prior_trials["methods"][k]["mae"]-performance["methods"][k]["mae"])<1e-6
        masks=dict(all=h>0,first=h<=first_transit,first12=h<=12)
        masks.update({f"{a}-{b}":(h>=a)&(h<=b) for a,b in n.rolling.BANDS})
        bands={prefix+k:n.rolling.summarize(q,y,mask&sel,t)
               for k,mask in masks.items() for prefix,sel in (("",h>0),("full_",t+336*H<=last))}
        results[p]=dict(issues=len(issues),before_storage=control["starts"],old_starts=prior_trials["starts"],method_starts={k:len(set(t[np.isfinite(v)&np.isfinite(y)].tolist())) for k,v in q.items()},maximum=float(stats[:,1].max()),
                        min_ratio=stats[:,2:].min(axis=0).tolist(),max_ratio=stats[:,2:].max(axis=0).tolist(),
                        negative={k:int((v<0).sum()) for k,v in q.items()},bands=bands)
    return dict(periods=results,sha256={p.name:n.digest(p) for p in files})
