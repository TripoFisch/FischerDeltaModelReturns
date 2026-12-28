"""A paired comparison on daily means. Equal weight per eligible gauge-day."""
from pathlib import Path
import hashlib
import json

import numpy as np

HERE=Path(__file__).resolve().parent
BASE=HERE.parent/"assimilation/conditional-event-results.json"
STORM=HERE.parent/"bay_marsh_20261227/november.json"
PREV=HERE.parent/"bay_november_20261227"


def read(path):
    return json.loads(path.read_bytes())


def hashes(files):
    return {f.name:hashlib.sha256(f.read_bytes()).hexdigest() for f in files}


def score(rows,keys):
    out={"n":len(rows)}
    if not rows:
        return out
    y=np.array([r["measured"] for r in rows])
    assert np.all(y>0)
    for field in keys:
        v=np.array([r[field] for r in rows])-y
        out[field]={"bias":float(v.mean()),"mae":float(abs(v).mean()),
                    "relative":float(np.mean(abs(v)/y)),
                    "rms":float(np.mean(v**2)**0.5)}
    return out


def summary(rows,keys,sites):
    group={"all":score(rows,keys),"leads":{},"sites":{}}
    for lo,hi in [(1,2),(3,5),(6,10),(11,14),(14,14)]:
        group["leads"][f"{lo}-{hi}"]=score(
            [r for r in rows if lo<=r["lead_day"]+1<=hi],keys)
    for site in sites:
        group["sites"][site]=score([r for r in rows if r["gauge"]==site],keys)
    return group


def common(control,candidate,holds,origin,*,same_flow=True):
    rows=[]
    assert len(control)==len(candidate)
    for a,b in zip(control,candidate):
        assert all(a[k]==b[k] for k in ("group","gauge","lead_day","measured","samples",
                                         "full_day","available_hours"))
        if same_flow:
            assert a["free"]==b["free"]
        if a["group"]!="held_out":
            continue
        row=dict(a,candidate=b["assimilated"],changed_free=b["free"])
        last=holds[a["gauge"]]
        if last:
            t,v,unit=last
            assert unit=="uS/cm" and 0<=origin-t<=21600
            row["hold"]=v
        rows.append(row)
    return rows


def balance(branch):
    return {k:branch[k+"_mass_check"]["unaccounted_over_mass"] for k in ("analysis","free")}


def evaluate():
    prior=read(BASE)["events"]
    paths=[BASE,STORM,PREV/"hourly.json",PREV/"gauges.json",HERE/"season.py",Path(__file__)]
    seasonal=[]
    result={"cases":{}}
    for event in prior:
        case=event["case"]
        path=HERE/(case+".json")
        paths.append(path)
        data=read(path)
        assert data["origin"]==event["origin"] and data["end"]==event["end"]
        assert data["sources"]["season.py"]==hashes([HERE/"season.py"])["season.py"]
        assert data["sources"]["hourly.py"]==hashes([PREV/"hourly.py"])["hourly.py"]
        old=data["control"]
        alt=data["candidate"]
        for k in ("initial_state_sha256","branch_state_sha256","branch_time","analysis_observation_cutoff"):
            assert old["pairing"][k]==alt["pairing"][k]
        assert old["pairing"]["analysis_observation_cutoff"]==event["origin"]
        assert old["prediction_sha256"]["free"]==alt["prediction_sha256"]["free"]
        rows=common(old["rows"],alt["rows"],data["hold"],data["origin"])
        original={(r["gauge"],r["lead_day"]):r for r in event["held_out_rows"]}
        assert len(original)==len(rows)==112
        peak=0.
        for r in rows:
            ref=original[r["gauge"],r["lead_day"]]
            assert r["measured"]==ref["measured"] and r["samples"]==ref["samples"]
            peak=max(peak,*(abs(r[k]-ref[k]) for k in ("free","assimilated")))
        seasonal.extend(rows)
        paired=[r for r in rows if "hold" in r]
        keys=["free","assimilated","candidate"]
        group=summary(rows,keys,data["held_out"])
        tests={**group["sites"],**group["leads"]}
        changes={k:s["candidate"]["mae"]/s["assimilated"]["mae"]-1 for k,s in tests.items()}
        group.update(against_hold=summary(paired,keys+["hold"],data["held_out"]),
                     used=[x["analysis"][0]["used"] for x in (old,alt)],
                     largest_relative_regression=max(changes.values()),
                     regressions_over_five_percent={k:x for k,x in changes.items() if x>0.05},
                     control_peak_difference=peak,
                     identical_historical_prediction=old["prediction_sha256"]==event["prediction_sha256"],
                     control_balance=balance(old),trial_balance=balance(alt))
        result["cases"][case]=group
    result["three"]=summary(seasonal,keys,data["held_out"])
    result["all_holds"]=score([r for r in seasonal if "hold" in r],keys+["hold"])
    storm=read(STORM)
    sparse=common(storm["rows"],read(PREV/"hourly.json")["rows"],
                  {k:v["hold"] for k,v in read(PREV/"gauges.json")["stations"].items()},storm["origin"])
    result["four"]=score(seasonal+sparse,keys)
    result["sha256"]=hashes(paths)
    return result


def inlet():
    alt=read(HERE/"inlet.json")
    old=read(STORM)
    assert all(alt["checks"]["match"].values()) and all(alt["checks"]["states"].values())
    assert alt["sources"]["inlet.py"]==hashes([HERE/"inlet.py"])["inlet.py"]
    holds={k:v["hold"] for k,v in read(PREV/"gauges.json")["stations"].items()}
    rows=common(old["rows"],alt["rows"],holds,old["origin"],same_flow=False)
    assert len(rows)==58 and all("hold" in r for r in rows)
    result=summary(rows,["free","assimilated","changed_free","candidate","hold"],old["held_out"])
    result.update(control_balance=balance(old),trial_balance=balance(alt),
                  sha256=hashes([STORM,PREV/"gauges.json",HERE/"inlet.json",Path(__file__)]))
    return result


if __name__=="__main__":
    import sys
    print(json.dumps(inlet() if "--inlet" in sys.argv else evaluate(),indent=2,allow_nan=False))
