"""Diagnose the August transport gate without accepting a failed source record."""
from bridge import direct, qd, source, outputs, mass, sha
import numpy as np


def probe():
    st,obs,codes=direct("aug19")
    w,src,g,i,last,_,clock=st[:7]
    a=i+288
    b=i+8*288
    rows={}
    for k in ["rivers","drains","incoming"]:
        rr,y,_,bud=qd.run(w,source(src,g,last,k),g,a,b,obs,every=3)
        j,m=np.unravel_index(y.argmin(),y.shape)
        rows[k]=dict(start=clock[a],end=clock[b],last=clock[rr[-1]],finite=bool(np.isfinite(y).all()),
                     minimum=y.min(),maximum=y.max(),first_minimum=[codes[m],int(clock[rr[j]])],
                     negatives=int((y<0).sum()),mass_error=mass(bud),budget=bud,trace=sha(y.tobytes()))
        print(k,y.min(),int((y<0).sum()),clock[rr[-1]]-clock[b],flush=True)
        outputs("august-check",rows)


if __name__=="__main__":
    probe()
