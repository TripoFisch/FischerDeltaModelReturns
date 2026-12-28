"""Paired station and horizon scores, with exact matching before aggregation."""
import hashlib
import json
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
PREV = HERE.parent / "bay_marsh_20261227/november.json"
GAUGES = HERE/"gauges.json"


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def scores(data, keys):
    out = {"n":len(data)}
    if data:
        for key in keys:
            err=np.array([r[key]-r["measured"] for r in data])
            out[key]={"bias":float(err.mean()),"mae":float(abs(err).mean()),
                      "rms":float(np.mean(err**2)**0.5)}
    return out


def breakdown(rows, keys):
    def report(group):
        by_band={}
        for a,b in [(1,2),(3,5),(6,10),(11,14),(14,14)]:
            part=[r for r in group if a<=r["lead_day"]+1<=b]
            by_band[f"{a}-{b}"]=scores(part,keys)
        return {"all":scores(group,keys),"leads":by_band}
    return report(rows)


def evaluate(candidate=False):
    old=json.loads(PREV.read_bytes())
    obs=json.loads(GAUGES.read_bytes())
    assert obs["control_sha256"]==digest(PREV)
    assert obs["script_sha256"]==digest(HERE/"gauges.py")
    assert obs["verification_sha256"]==old["effective_inputs_sha256"]["verification_observations"]
    rows=old["rows"]
    assert len(rows)==obs["n_verified"]
    files=[PREV,GAUGES,Path(__file__)]
    keys=["free","assimilated"]
    extra={}
    if candidate:
        current=HERE/"hourly.json"
        new=json.loads(current.read_bytes())
        assert new["source_sha256"]==digest(HERE/"hourly.py")
        assert len(new["rows"])==len(rows)
        assert new["own_water_sha256"]==old["own_water_sha256"]
        for r,s in zip(rows,new["rows"]):
            assert {k:v for k,v in r.items() if k!="assimilated"}=={
                   k:v for k,v in s.items() if k!="assimilated"}
            r["hourly"]=s["assimilated"]
        keys.append("hourly")
        files.extend([current,HERE/"hourly.py"])
        extra["stations_used"]=[a["analysis"][0]["used"] for a in (old,new)]
        extra["balance_fraction"]=[a["analysis_mass_check"]["unaccounted_over_mass"]
                                   for a in (old,new)]
    for r in rows:
        hold=obs["stations"][r["gauge"]]["hold"]
        if hold is not None:
            t,value,unit=hold
            assert old["origin"]-21600<=t<=old["origin"] and unit=="uS/cm"
            r.update(hold=value,age_s=old["origin"]-t)
    result={"sha256":{p.name:digest(p) for p in files},**extra}
    for group in ("held_out","given"):
        subset=[r for r in rows if r["group"]==group]
        paired=[r for r in subset if "hold" in r]
        stations={}
        for site in old[group]:
            part=[r for r in subset if r["gauge"]==site]
            ok=[r for r in part if "hold" in r]
            stations[site]={"full":scores(part,keys),
                            "with_hold":scores(ok,keys+["hold"]),
                            "hold_age_s":ok[0]["age_s"] if ok else None}
        result[group]={"full":breakdown(subset,keys),"paired":breakdown(paired,keys+["hold"]),
                       "sites":stations}
    return result


if __name__=="__main__":
    import sys
    print(json.dumps(evaluate("--hourly" in sys.argv),indent=2,allow_nan=False))
