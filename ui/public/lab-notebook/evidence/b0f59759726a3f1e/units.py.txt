"""Do internal concentration units matter at the numerical zero boundary?"""
from source_tag import direct, qd, sha
from variants import available
from dataclasses import replace
from pathlib import Path
import numpy as np
import json


def main():
    c="oct18"
    st,obs,codes=direct(c)
    w,src,g,i,n,_,clock=st[:7]
    given=json.loads(Path(c+"-pulse-ec.json").read_bytes())
    first=i-2016
    assert first==0 and clock[i]-clock[first]==604800
    obs=obs+[("Discovery Bay model","pool",g.pool_names.index("discovery_bay"),"pool_mean")]
    labels=codes+["pool"]
    report={}
    for scale in (1,1000,4096):
        zero=np.zeros(n+1)
        dye={k:zero for k in g.qext_names}
        for node in ("115","121"):
            k=g.qext_names[available(g,src,node)]
            target=zero.copy()
            target[1:i+1]=src.conc[k][1:i+1].astype(float)/scale
            dye[k]=target
        modified=replace(src,conc=dye,boundary={k:zero for k in src.boundary})
        rr,y,_,b=qd.run(w,modified,g,first,n,obs,every=3)
        assert sha(clock[rr[rr>i]].tobytes())==given["times"] and np.isfinite(y).all()
        if scale==1:
            assert sha(y.tobytes())==given["digest"]
            reference=y.copy()
            times=clock[rr]
        np.testing.assert_array_equal(times,clock[rr])
        out=y*scale
        err=abs(out-reference)
        rows,cols=np.where(out<0)
        rel=abs(b["unaccounted"])/max(1.,b["in"])
        report[str(scale)]=dict(original=sha(y.tobytes()),converted=sha(out.tobytes()),minimum=out.min(),
             negatives=len(rows),subnormal_count=int(((out<0)&(abs(out)<np.finfo(float).tiny)).sum()),
             examples=[[int(times[t]),labels[j],out[t,j]] for t,j in list(zip(rows,cols))[:8]],
             maximum_difference=err.max(),budget=b,relative=rel,n=out.size,
             equivalent=bool(err.max()<1e-6 and rel<1e-6))
        print(scale,out.min(),len(rows),err.max(),rel,flush=True)
        Path("underflow.json").write_text(json.dumps(report,allow_nan=False,indent=2)+"\n")


if __name__=="__main__":main()
