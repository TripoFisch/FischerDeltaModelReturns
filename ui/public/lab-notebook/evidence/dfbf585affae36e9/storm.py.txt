"""Compare on complete common support. Never infer new skill from a replay."""
from pathlib import Path
import json
import hashlib
import sys

HERE = Path(__file__).resolve().parent
BASE = HERE.parent / "assimilation/own-forecast-origin-results.json"


def evaluate(path):
    control, test = [json.loads(p.read_bytes()) for p in (BASE,path)]
    assert test["forecast_hours"] == 332 and test["hydraulics"] == "own"
    assert test["origin"] == test["pairing"]["analysis_observation_cutoff"]
    assert test["pairing"]["identical_before_analysis"]
    checked = ("origin","end","forecast_hours","hydraulics","settings","given","held_out",
               "not_placed","tidefile_sha256","observation_store_sha256",
               "region_sha256","effective_inputs_sha256","archived_inputs_sha256",
               "own_water_sha256","prediction_sha256")
    out = {"sha256":{p.name: hashlib.sha256(p.read_bytes()).hexdigest()
                     for p in (BASE,path,Path(__file__))},
           "unchanged":{k:control[k]==test[k] for k in checked}}
    for key in checked:
        if isinstance(control[key],dict) and control[key]!=test[key]:
            out["changed_"+key] = sorted(k for k in control[key].keys()|test[key].keys()
                                       if control[key].get(k)!=test[key].get(k))
    out["mass"] = {k:test[k] for k in ("free_mass_check","analysis_mass_check")}
    out["hours"] = test["forecast_hours"]
    out["analysis"] = test["pairing"]
    out["held_out"] = test["held_out_by_station"]
    out["by_day"] = test["held_out_by_day"]
    tests = [r for r in test["rows"] if r["group"]=="held_out"]
    prior = [r for r in control["rows"] if r["group"]=="held_out"]
    out["station_days"] = len(tests)
    fields = ("gauge","lead_day","measured","samples","available_hours","full_day")
    paired = len(tests)==len(prior) and all(
        all(a[f]==b[f] for f in fields) for a,b in zip(tests,prior))
    out["identical_support"] = paired
    if paired and all(out["unchanged"][k] for k in ("origin","end","settings","effective_inputs_sha256")):
        out["max_daily_change"] = {k:max(abs(a[k]-b[k]) for a,b in zip(tests,prior))
                                   for k in ("free","assimilated")}
        out["mae_delta_by_station"] = {
            site:{k:record[k]-control["held_out_by_station"][site][k]
                  for k in ("free_mae","assimilated_mae")}
            for site,record in out["held_out"].items()}
    return out


if __name__=="__main__":
    print(json.dumps(evaluate(Path(sys.argv[1])),indent=2,allow_nan=False))
