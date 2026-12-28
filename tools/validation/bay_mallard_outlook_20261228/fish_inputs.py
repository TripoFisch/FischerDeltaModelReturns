"""Check model inputs only. No detection or abundance records are involved."""
from pathlib import Path
import tomllib
import numpy as np
from outlook import HERE,roll,METHODS,BANDS,QUANTITIES,SITES,sc,sha

SPEC=HERE.parents[2]/"regions/sf-bay-delta/fishing.toml"


def classes(salt,temp,spec):
    def inside(x,bounds):
        return (x>=bounds[0])&(x<=bounds[1])
    w=spec["white_sturgeon"]
    g=spec["green_sturgeon"]
    thresholds=[r["below"] for r in w["salinity_bands"]]
    return dict(white_salinity=np.searchsorted(thresholds,salt,side="right"),
                white_temperature=inside(temp,w["caught_temperature_c"]),
                green_both=inside(temp,g["temperature_c"])&inside(salt,g["salinity_psu"]))


def counts(a):
    y=a[:,0]
    out=dict(n=len(y),observed={str(k):int((y==k).sum()) for k in np.unique(y)})
    for j,method in enumerate(METHODS):
        x=a[:,j+1]
        out[method]=dict(wrong=int((x!=y).sum()))
        if y.dtype.kind=="b":
            out[method].update(missed=int((y&~x).sum()),false_in=int((~y&x).sum()))
    return out


def evaluate():
    obs,_=sc.observations()
    spec=tomllib.loads(SPEC.read_bytes().decode("utf-8"))
    out={}
    for site in SITES:
        records={}
        for name in QUANTITIES:
            _,rows=roll(obs[site+"_"+name],name)
            records[name]={(t,i):x.mean(axis=0)for t,i,x in rows}
        salt,temp=records.values()
        joint=sorted(salt.keys()&temp.keys())
        days=[k[1]for k in joint]
        arrays=classes(np.array([salt[k]for k in joint]),np.array([temp[k]for k in joint]),spec)
        out[site]={tag:{name:counts(x[[lo<=d<=hi for d in days]])for name,x in arrays.items()}
                   for tag,(lo,hi) in BANDS.items()if any(lo<=d<=hi for d in days)}
    return dict(scores=out,source={p.name:sha(p)for p in [SPEC,Path(__file__),HERE/"outlook.py",sc.HERE/"rushgauge.npz"]})
