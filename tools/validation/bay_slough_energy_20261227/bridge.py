"""March the accounting volume from 300 through 302 without double counting."""
import numpy as np
from reach import inputs, sample, sha, component, HERE


def resolve(v,which):
    q=v["ref" if which else "q"][1:]
    vol=v["ref_v" if which else "v"]
    ext=v["ref_step" if which else "step"][1:]
    ids=v["ids"].tolist()
    rate=np.diff(vol,axis=0)/300
    ix=ids.index(379)
    assert list(v["edges"][ix])==[339,300]
    incoming=q[:,ix].mean(axis=1)
    inside=(300,301,302)
    terms={"379_half":rate[:,ix]/2}
    for j,(c,(u,d)) in enumerate(zip(ids,v["edges"],strict=True)):
        if c==379:
            continue
        if u in inside and d in inside:
            terms[str(c)+"_storage"]=rate[:,j]
        elif u in inside or d in inside:
            terms[str(c)+"_out"]=q[:,j,0] if u in inside else -q[:,j,1]
    for j,n in enumerate(v["xnodes"]):
        if n in inside:
            terms["ext_"+str(j)]=-ext[:,j]
    assert {"380_storage","381_storage","382_out"}<=terms.keys()
    terms["residual"]=incoming-sum(terms.values())
    return incoming,terms


def evaluate():
    v,m,obs,mask,files=inputs()
    files["bridge.py"]=sha(HERE/"bridge.py")
    assert not set(m["unsupported"])&{300,301,302,303,304}
    t=v["t"][1:]
    h=(t-m["origin"])/3600
    tests={}
    for ref,name in enumerate(("Sturgeon","DSM2")):
        inlet,terms=resolve(v,ref)
        residual=sample.hydro.stat(terms["residual"])
        tests[name]=out=dict(budget=residual,closed=residual["rms"]<.01 and residual["peak"]<1)
        for site,ch in sample.INLETS.items():
            ok=mask[1:].copy()
            ok[ok]=np.isfinite(obs[site][:,0])
            q=v["ref" if ref else "q"][1:]
            y=q[:,list(v["ids"]).index(ch)].mean(axis=1)
            ends=q[:,list(v["ids"]).index(382)]
            out[site]={}
            for label,start,end in (("all",0,332),("first",0,168),("second",168,332)):
                ix=ok&(h>start)&(h<=end)
                sig=component(t[ix],y[ix])
                def report(x):
                    b=component(t[ix],x[ix])
                    return dict(amplitude=float(np.linalg.norm(b)),projection=float(b@sig/(sig@sig)))
                row=dict(n=int(ix.sum()),amplitude=float(np.linalg.norm(sig)),
                          end_302=report(ends[:,0]),end_304=report(-ends[:,1]))
                if site=="SUT":
                    assert np.array_equal(inlet,y)
                    row["terms"]={k:report(a) for k,a in terms.items()}
                    row["sum"]=sum(r["projection"] for r in row["terms"].values())
                    assert abs(row["sum"]-1)<1e-7
                out[site][label]=row
    return dict(source=files,scores=tests)
