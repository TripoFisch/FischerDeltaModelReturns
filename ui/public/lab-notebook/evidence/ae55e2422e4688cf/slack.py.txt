"""Predeclared secondary speed and uncertainty gates on released test sites."""
from pathlib import Path
import json
import numpy as np
import pandas as pd
from issue import DAY,profile,samples,sealed
from observed import finite
from observation import stamp
from spread import tide
from windows import pair
import fortnight
from verify_profiles import aggregate


def run():
    fortnight.DAY = DAY
    scores,scales = [],[]
    inventory = json.loads(Path("instrument.json").read_text())
    proof = json.loads(Path("predictions.json").read_text())
    old = pd.read_csv("velocity.csv").query('case=="primary"')
    for m in inventory:
        site = m["site"]
        if site not in set(old.site):
            continue
        a = samples(m,False)
        b = samples(m,True)
        t,x = a[0],dict(profile(site,a))["primary"]
        at,y = b[0],dict(profile(site,b))["primary"]
        issue = stamp(m["start"])+28*1440
        assert t[-1]<issue<=at[0]
        delta = at-issue
        valid = finite(x)
        scale = np.sqrt(np.mean((.5*(x[valid,0]-x[valid,1]))**2))
        err = np.sqrt(np.mean(((x[valid]-tide(t,x,t[valid])).mean(1))**2))
        scales.append(dict(site=site,shear=scale,prior_error=err))
        saved = sealed(site,"primary",proof)
        p = {k:saved[k][delta] for k in ("lunar","agree","hold")}
        u = p["lunar"].mean(1)
        s = p["lunar"][:,0]-u
        change = p["agree"][:,0]-p["lunar"][:,0]
        w = u*u/(u*u+scale**2)
        weights = {"speed":w,"reverse":1-w,"error":u*u/(u*u+err**2)}
        for key,value in weights.items():
            p[key] = pair(u,s+value*change)
        p["cap"] = pair(u,s+np.clip(change,-abs(s),abs(s)))
        y[~finite(y)] = np.nan
        batch = []
        fortnight.evaluate(site,m["issue"][:10],at,y,p,[],batch,baseline="lunar")
        for row in batch:
            k = row["method"]
            row.update(case="primary",group="Atlantic" if site.startswith("NYH")
                       else "earlier" if m["start"]=="2013-06-01" else "Delta")
            if k!="hold":
                assert abs(p[k].mean(1)-u).max()<1.e-12
            from response import opposed
            row["signed_hits"] = int((opposed(y)&opposed(p[k])&(y[:,0]*p[k][:,0]>0)).sum())
            for key,i,j in [("week1",0,7),("week2",7,14),("final",13,14)]:
                mask = (delta>=1440*i)&(delta<1440*j)&finite(y)
                row[key] = (np.sqrt(np.mean((y[mask]-p[k][mask])**2))
                            if mask.sum()>=.8*DAY*(j-i) else np.nan)
            if k in ("agree","lunar","hold"):
                ref = old[(old.site==site)&(old.method==k)].iloc[0]
                for metric in ("rmse","final","hits","false","misses","flood_lost","ebb_lost"):
                    np.testing.assert_allclose(row[metric],ref[metric],rtol=1.e-8)
            scores.append(row)
    data = pd.DataFrame(scores)
    summary = aggregate(data)
    for key,table in [("scores",data),("scales",pd.DataFrame(scales)),("summary",summary)]:
        table.to_csv("slack-"+key+".csv",index=False,float_format="%.10g")
    print(summary[summary.group=="all"].round(6).to_string(index=False))


if __name__=="__main__":
    run()
