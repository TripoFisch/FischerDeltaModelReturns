"""Follow only the water injected during the seven days before launch."""
from source_tag import HERE, CASES, BANDS, direct, sha, qd, group
from dataclasses import replace
import json
import numpy as np
import sys


def pulse(c,name):
    assert name in ("rivers","drains")
    st,obs,codes=direct(c)
    w,src,g,i,last,_,clock=st[:7]
    assert clock[i]-clock[0]==7*86400
    impulse=np.zeros(last+1)
    impulse[1:i+1]=1.
    empty=np.zeros_like(impulse)
    use={"drains"} if name=="drains" else {"sac","vernalis"}
    flows={s:impulse if group(s) in use else empty for s in g.qext_names}
    source=replace(src,conc=flows,boundary={k:empty for k in src.boundary})
    rr,y,tr,b=qd.run(w,source,g,0,last,obs,every=3)
    assert np.isfinite(y).all() and y.min()>=0.
    residual=abs(b["unaccounted"])/max(1.,b["in"])
    assert residual<1.e-6
    h=(clock[rr]-clock[i])/3600
    doc=dict(case=c,tag=name,minimum=y.min(),maximum=y.max(),issue=clock[i],start=clock[0],
             end=clock[last],relative=residual,budget=b,columns=codes,scores={},
             times=sha(clock[rr[h>0]].tobytes()),output=sha(y.tobytes()),
             inputs=sum(v is impulse for v in flows.values()))
    for band,(a,z) in BANDS.items():
        ok=(h>a)&(h<=z)
        doc["scores"][band]=dict(readings=int(ok.sum()),mean=y[ok].mean(0).tolist())
    doc["at_issue"]=y[h==0].reshape(-1).tolist()
    print(c,name,residual,flush=True)
    (HERE/(c+"-past-"+name+".json")).write_text(json.dumps(doc,allow_nan=False,
                default=lambda x:x.item(), separators=(",",":"))+"\n")


if __name__=="__main__":
    for c in sys.argv[2:]:
        pulse(c,sys.argv[1])
