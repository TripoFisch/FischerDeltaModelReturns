"""Concentration increments conditional on sustained reported direction."""
import numpy as np
from paired_rush import load,sc,H,M2,sha,SITES,hydro,BASE,Path


def tally(q,signals,t):
    out={"observations":len(t)}
    if len(t)<2:
        return out
    flow=np.array([q[k]for k in t])
    mean=(flow[1:]+flow[:-1])*.5
    adjacent=np.diff(t)==H
    pos=adjacent&(flow[:-1]>0)&(flow[1:]>0)
    neg=adjacent&(flow[:-1]<0)&(flow[1:]<0)
    out.update(gaps=int((~adjacent).sum()),crossing=int((adjacent&~(pos|neg)).sum()))
    for key,ix in (("positive",pos),("negative",neg)):
        n=int(ix.sum())
        part={"n":n,"supported":n>=24}
        if n:
            part["mean_q"]=float(mean[ix].mean())
            for label,s in signals.items():
                delta=np.diff([s[k]for k in t])[ix]
                part[label]=dict(mean=float(delta.mean()),median=float(np.median(delta)),
                    rise=int((delta>1e-10).sum()),fall=int((delta< -1e-10).sum()),
                    unchanged=int((abs(delta)<=1e-10).sum()))
        out[key]=part
    return out


def evaluate():
    data,meta,files=load()
    a,gauges=hydro.inputs()
    q=data[SITES[0]+"_discharge"]
    assert meta[SITES[0]+"_discharge"]["unit"]=="m3/s"
    series={"conductance":data[SITES[0]+"_specific_conductance"],"salinity":data[SITES[1]+"_salinity"]}
    index=list(a["ids"]).index(489)
    model={s:float(x.mean())for s,x in zip(a["t"],a["q"][:,index],strict=True)}
    t=np.array(sorted(set(q)&set(series["conductance"])&set(series["salinity"])&set(model)))
    t=t[(t>a["origin"])&(t<=a["end"])]
    assert all(abs(gauges["Mallard"][k]-q[k])<1e-10 for k in t)
    origin=a["origin"]
    out={}
    for label,lo,hi in (("all",0,332),("first",0,168),("second",168,332)):
        ix=t[(t>origin+lo*H)&(t<=origin+hi*H)]
        row=tally(q,series,ix)
        row["missing_h"]=int(hi-lo-len(ix))
        if len(ix)>=72 and np.ptp(ix)>=72*H:
            fit={k:sc.tide(ix,np.array([x[j]for j in ix]))for k,x in {"reported":q,"modeled":model,**series}.items()}
            row["fit"]=fit
            row["lag_vs_model"]={k:(f["peak_h"]-fit["modeled"]["peak_h"]+.5*M2)%M2-.5*M2 for k,f in fit.items()}
        out[label]=row
    for p in (hydro.WATER,hydro.GAUGES,Path(hydro.__file__),Path(__file__)):
        files[p.relative_to(BASE).as_posix()]=sha(p)
    return dict(results=out,source=files)
