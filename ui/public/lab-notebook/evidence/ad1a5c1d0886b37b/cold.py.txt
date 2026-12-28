"""Score the two environmental bounds separately and in combination."""
from cooling import leads,prepare,sha,Path,DAY,SITES,BANDS,outlook,METHODS
from fish_inputs import SPEC,classes,tomllib
import numpy as np


def matrix(truth,estimates,dates):
    def count(x):
        return dict(pairs=int(x.sum()),dates=len(set(dates[x].tolist())))
    out=dict(inside=count(truth),outside=count(~truth),methods={})
    for method,y in estimates.items():
        out["methods"][method]=dict(missed_outside=count(~truth&y),false_outside=count(truth&~y))
    return out


def evaluate():
    _,starts,data,pool,received,files=prepare()
    obs,_=outlook.sc.observations()
    spec=tomllib.loads(SPEC.read_text("utf8"))
    results={}
    for s in SITES:
        _,rows=leads(data[s],s,starts,pool,received)
        _,salt=outlook.roll(obs[s+"_salinity"],"salinity")
        salt={(t,d):x.mean(axis=0)for t,d,x in salt}
        combined=[(t,d,x.mean(axis=0),salt[t,d])for t,d,x in rows if (t,d)in salt]
        result=results[s]={}
        for label,(lo,hi) in BANDS.items():
            group=[r for r in combined if lo<=r[1]<=hi]
            if not group:
                continue
            dates=np.array([t+d*DAY for t,d,*_ in group])
            heat,sal=(np.vstack([row[k]for row in group])for k in [2,3])
            truth=classes(sal[:,0],heat[:,0],spec)
            hold=classes(sal[:,1],heat[:,1],spec)
            methods={m:classes(sal[:,2],heat[:,i+1],spec)for i,m in enumerate(METHODS)}
            methods["both_held"]=hold
            bounds=spec["green_sturgeon"]
            def outside(values,limits):
                return (values<limits[0])|(values>limits[1])
            hot=outside(heat[:,0],bounds["temperature_c"])
            salty=outside(sal[:,0],bounds["salinity_psu"])
            assert np.array_equal(hot|salty,~truth["green_both"])
            item=result[label]=dict(temperature_only=int((hot&~salty).sum()),salinity_only=int((~hot&salty).sum()),
                                    both=int((hot&salty).sum()),dates=len(np.unique(dates)))
            for key in ("green_both","white_temperature"):
                item[key]=matrix(truth[key],{method:x[key]for method,x in methods.items()},dates)
            item["white_salt_errors"]={k:int((x["white_salinity"]!=truth["white_salinity"]).sum())
                                        for k,x in methods.items()}
    for p in [SPEC,Path(__file__),Path(__file__).parent.parent/"bay_mallard_outlook_20261228/fish_inputs.py"]:
        files[p.name]=sha(p)
    return dict(scores=results,source=files)
