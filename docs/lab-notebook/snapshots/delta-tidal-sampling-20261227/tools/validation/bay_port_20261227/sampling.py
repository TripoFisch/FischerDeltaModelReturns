"""Pair the original, equal-hour and time-coverage initializations."""
from pathlib import Path
import sys
import json
import hashlib
import numpy as np

HERE = Path(__file__).resolve().parent
SEASONS = HERE.parent/"bay_seasons_20261227"
sys.path.insert(0,str(SEASONS))
import paired

CASES = ("sep03","oct03","nov02","nov19")


def read(case):
    storm = case=="nov19"
    f = paired.STORM if storm else SEASONS/(case+".json")
    orig = paired.read(f)
    ref = orig if storm else orig["control"]
    hour = paired.read(paired.PREV/"hourly.json") if storm else orig["candidate"]
    holds = ({k:v["hold"] for k,v in paired.read(paired.PREV/"gauges.json")["stations"].items()}
             if storm else orig["hold"])
    trial = paired.read(HERE/(case+"-trial.json"))
    for p in [f,HERE/"capture.py",HERE/(case+"-profile.npz"),HERE.parent/"assimilation/forecast_origin.py",
              HERE.parents[2]/"python/fdmr_plugins/transport/assimilate.py"]:
        assert trial["sha256"][p.name]==hashlib.sha256(p.read_bytes()).hexdigest(),p
    assert trial["control"]==ref["prediction_sha256"] and trial["water"]==orig["own_water_sha256"]
    return orig,ref,hour,holds,trial


def evaluate():
    result = {"cases":{}, "sha256":paired.hashes([Path(__file__),SEASONS/"paired.py",
              paired.PREV/"hourly.json", paired.PREV/"gauges.json",
              *[HERE/(c+"-trial.json") for c in CASES]])}
    group = []
    keys = ["free","assimilated","hourly","candidate","hold"]
    for c in CASES:
        data,ref,hour,holds,trial = read(c)
        alt = trial["candidate"]
        assert alt["pairing"]["analysis_observation_cutoff"]==data["origin"]
        for k in ("initial_state_sha256","branch_state_sha256","branch_time","identical_before_analysis"):
            assert ref["pairing"][k]==alt["pairing"][k]
        assert ref["prediction_sha256"]["free"]==alt["prediction_sha256"]["free"]
        rows = paired.common(ref["rows"],alt["rows"],holds,data["origin"])
        other = paired.common(ref["rows"],hour["rows"],holds,data["origin"])
        assert len(rows)==(58 if c=="nov19" else 112)
        for r,t in zip(rows,other,strict=True):
            assert "hold" in r
            r["hourly"] = t["candidate"]
        checks = paired.summary(rows,keys,data["held_out"])
        tests = {**checks["sites"],**checks["leads"]}
        ratios = {k:s["candidate"]["mae"]/s["assimilated"]["mae"]-1
                  for k,s in tests.items() if s["n"] and s["assimilated"]["mae"]>0}
        checks.update(used=[s["analysis"][0]["used"] for s in (ref,hour,alt)],
                      same_prediction=ref["prediction_sha256"]==alt["prediction_sha256"],
                      budget=paired.balance(alt), max_increase=max(ratios.values()),
                      regressions={k:v for k,v in ratios.items() if v>.05})
        result["cases"][c] = checks
        group.extend(rows)
    result["four"] = paired.score(group,keys)
    return result


if __name__=="__main__":
    print(json.dumps(evaluate(),indent=2))
