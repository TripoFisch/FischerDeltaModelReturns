"""Run the unchanged four slack alternatives back through earlier issues."""
import os
from pathlib import Path
import numpy as np
import pandas as pd
from cadence import field
from spread import project,tide
from observed import finite
from windows import pair
import fortnight


def check(name,cases):
    old = pd.read_csv(Path(os.environ["RESEARCH"])/"build"/"cadence"/("spread-"+name+"-scores.csv"))
    runs = []
    for site,month,t,x,at,y in cases:
        assert t[-1]<at[0]
        valid = finite(x)
        scale = np.sqrt(np.mean((.5*(x[valid,0]-x[valid,1]))**2))
        err = np.sqrt(np.mean(((x[valid]-tide(t,x,t[valid])).mean(1))**2))
        saved = project(t,x,at,[])
        p = {k:saved[k] for k in ("lunar","agree","hold") if k in saved}
        u = p["lunar"].mean(1)
        s = p["lunar"][:,0]-u
        change = p["agree"][:,0]-p["lunar"][:,0]
        w = u*u/(u*u+scale**2)
        weights = {"speed":w,"reverse":1-w,"error":u*u/(u*u+err**2)}
        for key,value in weights.items():
            p[key] = pair(u,s+value*change)
        p["cap"] = pair(u,s+np.clip(change,-abs(s),abs(s)))
        assert max(abs(a.mean(1)-u).max() for k,a in p.items() if k!="hold")<1e-12
        fortnight.evaluate(site,month,at,y,p,[],runs,baseline="lunar")
    a = pd.DataFrame(runs)
    for k in ("lunar","agree","hold"):
        cols = ["rmse","final","hits","false","misses","flood_lost","ebb_lost"]
        ix = ["site","month"]
        left = a[a.method==k].set_index(ix).sort_index()[cols]
        right = old[old.method==k].set_index(ix).sort_index()[cols]
        assert left.index.equals(right.index)
        np.testing.assert_allclose(left,right,rtol=1.e-8)
    summary = fortnight.summarize(runs,"lunar")
    if name=="noaa":
        summary = summary.drop(columns=["lo","hi"])
    for key,output in [("summary",summary),("scores",a)]:
        output.to_csv("return-"+name+"-"+key+".csv",index=False,float_format="%.10g")
    print(name,summary[["method","error","day14","hits","false","wins","losses5",
                     "flood_penalty","ebb_penalty","flood_lost","ebb_lost"]].round(5).to_string(index=False))


if __name__=="__main__":
    fortnight.DAY = 96
    check("usgs",fortnight.forecast_windows([]))
    fortnight.DAY = 240
    check("noaa",((s,str(np.datetime64(int(at[0]),"m"))[:7],t,x,at,obs)
                  for s,t,x,at,obs in field()))
