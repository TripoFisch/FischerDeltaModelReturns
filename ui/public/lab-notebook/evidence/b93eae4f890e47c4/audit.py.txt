"""Matched daily thermal error and the temperature component of fishing flags."""
import json
import tomllib
from pathlib import Path
import numpy as np
import cycles as c


def summary(rows,methods):
    out=dict(days=len(rows),readings=sum(r["n"] for r in rows),
             sites=len({r["site"] for r in rows}),events=len({r["event"] for r in rows}))
    if rows:
        for k in methods:
            m=[r["methods"][k] for r in rows]
            out[k]=dict(mae=float(np.mean([g["mae"] for g in m])),
                        rms=float(np.mean([g["rms"]**2 for g in m])**.5),
                        bias=float(np.mean([g["bias"] for g in m])),
                        minimum=min(g["low"] for g in m),maximum=max(g["high"] for g in m),
                        outside=sum(g["outside"] for g in m))
    return out


def thermal(rows,methods,sites):
    def stats(selected):
        return summary(selected,methods)
    def split(selected):
        by_site={k:stats([r for r in selected if r["site"]==k]) for k in sites}
        by_event={k:stats([r for r in selected if r["event"]==k]) for k in c.cases()}
        covered=sum(row["sites"]>=4 for row in by_event.values())
        return dict(all=stats(selected),sites=by_site,events=by_event,covered=covered)
    return dict(overall=split(rows),first=split([r for r in rows if r["day"]<=7]),
                second=split([r for r in rows if r["day"]>7]),
                daily={str(d):stats([r for r in rows if r["day"]==d]) for d in range(1,15)})


def flags(rows,methods):
    cfg=tomllib.loads(c.FISH.read_text("utf8"))
    limits={"white":cfg["white_sturgeon"]["caught_temperature_c"],"green":cfg["green_sturgeon"]["temperature_c"]}
    out={}
    for label,(lo,hi) in limits.items():
        def outside(x):
            return (x<lo)|(x>hi)
        group=out[label]=dict(limits=[lo,hi])
        for name,week in (("all",rows),("first",[r for r in rows if r["day"]<=7]),
                          ("second",[r for r in rows if r["day"]>7])):
            y=outside(np.array([r["observed"] for r in week]))
            event=int(y.sum())
            none=len(y)-event
            result=group[name]=dict(outside=event,inside=none,supported=min(none,event)>=10)
            for key in methods:
                z=outside(np.array([r["methods"][key]["daily"] for r in week]))
                miss=int((y&~z).sum())
                false=int((~y&z).sum())
                result[key]=dict(miss=miss,false=false,accuracy=1-(miss+false)/len(y) if len(y) else None,
                                 balanced_error=(miss/event+false/none)/2 if min(event,none) else None)
    return out


def evaluate():
    availability,rows=c.flags_and_rows()
    outputs={}
    for area,feeds in c.config().items():
        group=outputs[area]={}
        sites=[f["site"] for f in feeds]
        for name,methods in (("base",c.BASE),("season",c.SEASON),("memory",c.MEMORY)):
            subset=[r for r in rows if r["area"]==area and all(k in r["methods"] for k in methods)]
            group[name]=dict(scores=thermal(subset,methods,sites),flags=flags(subset,methods))
    files=[c.FISH,c.CFG,c.REPORT,Path(c.phase.__file__),Path(c.habitat.__file__),Path(c.__file__),
           Path(__file__),Path(c.habitat.delta.__file__)]
    return dict(availability=availability,groups=outputs,days=rows,hashes={p.name:c.sha(p) for p in files})


if __name__=="__main__":
    print(json.dumps(evaluate(),indent=2,allow_nan=False))
