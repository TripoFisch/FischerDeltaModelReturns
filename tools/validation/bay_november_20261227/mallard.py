"""First Mallard. Gauge support and the step water balance at junction 398."""
import json
import numpy as np

from hydro import HERE, GAUGES, WATER, compare, inputs, score, stat
from skill import digest


def check(a,ref):
    q,vol,ext=(a[k] for k in (("ref","ref_v","ref_step") if ref else ("q","v","step")))
    idx=a["ids"].tolist().index
    mask=a["t"]>a["origin"]
    ch=[idx(j) for j in (488,489,490,491)]
    rate=np.diff(vol[:,ch],axis=0)[mask[1:]]/300
    net=q[mask][:,ch,0]-q[mask][:,ch,1]
    laterals=ext[mask][:,a["xnodes"]==398]
    node=np.column_stack((q[mask,idx(488),1],q[mask,idx(489),1],
                          -q[mask,idx(490),0],laterals))
    supply=np.maximum(node,0)
    draw=np.maximum(-node[:,1],0)
    draw_share=np.divide(draw,supply.sum(axis=1),out=np.zeros_like(draw),where=supply.sum(axis=1)>0)
    donors=draw_share @ supply * 300
    return {"junction":stat(node.sum(axis=1)),
            "mean_return_m3s":float(draw.mean()),"donors_m3":donors.tolist(),
            "fraction_488":float(donors[0]/donors.sum()),
            "channel_errors":{str(a["ids"][j]):stat(net[:,k]-rate[:,k])
                              for k,j in enumerate(ch)}}


def evaluate():
    a,gauges=inputs()
    data={"sha256":{p.name:digest(p) for p in [WATER,GAUGES,HERE/"hydro.py",HERE/"mallard.py"]}}
    for label,j in (("up",0),("down",1),("middle",None)):
        t,x,primary=compare(a,gauges,"Mallard",489,j)
        use=x[np.isfinite(x[:,0])]
        # Preserve the hold in observation orientation when comparing signs.
        opp=use.copy()
        opp[:,1:3]*=-1
        data[label]={"direct":primary,"opposite":score(opp)}
    data["balance"]={"Sturgeon":check(a,False),"DSM2":check(a,True)}
    return data


if __name__=="__main__":
    print(json.dumps(evaluate(),indent=2,allow_nan=False))
