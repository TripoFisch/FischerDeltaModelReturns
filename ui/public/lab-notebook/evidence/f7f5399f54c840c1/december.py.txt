"""Read the previously published 31st comparison at each observation's own time."""
from pathlib import Path
from collections import Counter
import sys
import json
import hashlib
import math

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/"bay_port_20261227"))
import match
import align


def stats(rows,held=False):
    methods=("promoted","dsm2","last") if held else ("promoted","dsm2")
    if held:
        rows=[r for r in rows if r["last"] is not None]
    counts=Counter(r["reading"] for r in rows)
    out={"pairs":len(rows),"unique":len(counts),"supported":len(counts)>=24}
    if not rows:
        return out
    # Equal weight to each observed timestamp. Never deduplicate by forecast error.
    def avg(x):
        return math.fsum(y/counts[r["reading"]] for r,y in zip(rows,x,strict=True))/len(counts)
    e={}
    for k in methods:
        v=e[k]=[r[k]-r["observed"] for r in rows]
        out[k]=dict(mae=avg(map(abs,v)),bias=avg(v),rms=math.sqrt(avg(y*y for y in v)))
    errors=list(zip(e["promoted"],e["dsm2"],strict=True))
    common=avg(((a+b)*.5)**2 for a,b in errors)
    opposite=avg(((a-b)*.5)**2 for a,b in errors)
    assert math.isclose(common+opposite,.5*sum(out[k]["rms"]**2 for k in methods[:2]),rel_tol=1.e-10)
    out["common_share"]=common/(common+opposite) if common+opposite else None
    out["disagreement_rms"]=2*math.sqrt(opposite)
    return out


def evaluate():
    cohorts,digest=match.load()
    out={}
    for k,stations in cohorts.items():
        event={}
        for site in ["ANH","JER","SJJ","EMM","CSE","CLL","PCT"]:
            rows=stations.get(site,[])
            _,paired,audit=align.pair(rows)
            detail={}
            for lo,hi in [(6,120),(6,24),(24,48),(48,72),(72,120)]:
                group=[r for r in paired if lo*3600<=r["reading"]-r["issue"]<hi*3600]
                detail[f"{lo}-{hi-1}"]=dict(both=stats(group),triple=stats(group,True))
            event[site]=dict(raw=len(rows),channels=sorted(set(r["channel"] for r in rows)),
                             audit=dict(audit),bands=detail)
        out[k]=event
    sources=[Path(__file__),Path(match.__file__),Path(align.__file__)]
    return dict(events=out,matched=digest,sha256={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in sources})


if __name__=="__main__":print(json.dumps(evaluate(),indent=2,allow_nan=False))
