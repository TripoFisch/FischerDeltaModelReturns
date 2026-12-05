"""Post-result processing attribution: reproduce the existing MRZ screening chain."""
from __future__ import annotations

import argparse
from collections import Counter
import importlib.util
import json
from pathlib import Path
from urllib.parse import parse_qs,urlparse

import numpy as np


def load(path,name):
    spec=importlib.util.spec_from_file_location(name,path)
    value=importlib.util.module_from_spec(spec)
    spec.loader.exec_module(value)
    return value


HERE=Path(__file__).resolve().parent
primary=load(HERE/"audit_primary.py","salinity_processing_primary")
run=primary.run


def main():
    from fdmr_adapters import cdec
    from fdmr_store import Value
    from fdmr_runner import forecast
    from fdmr_plugins.river_routing import model
    parser=argparse.ArgumentParser(description=__doc__)
    for key in ("primary","matched","out"):
        parser.add_argument("--"+key,type=Path,required=True)
    args=parser.parse_args()
    manifest=json.loads((args.primary/"manifest.json").read_text())
    grouped={"H":[],"E":[]}
    for item in manifest:
        query=parse_qs(urlparse(item["url"]).query)
        if query.get("Stations")==["MRZ"] and query.get("SensorNums")==["100"]:
            file=args.primary/item["file"]
            if run.sha(file)!=item["sha256"]:
                raise ValueError("primary bytes changed")
            grouped[query["dur_code"][0]].append(json.loads(file.read_text()))
    reconstructed={}
    data={}
    for duration,chunks in grouped.items():
        rows,_=primary.merge_rows(chunks,"MRZ",100,duration)
        raw=primary.numeric(rows)
        sensor=cdec.SENSORS["specific_conductance"]
        kept=cdec.screen([Value(t,v,None) for t,v in sorted(raw.items())],*sensor.plausible,sensor.max_spike)
        kept_map={value.t:value.value for value in kept}
        lo,hi=min(raw),max(raw)
        values=model.filled(forecast.on_grid([(v.t,v.value) for v in kept],lo,900,(hi-lo)//900+1,max_gap_s=6*3600))
        reconstructed[duration]={"first":lo,"values":np.array(values)}
        data[duration]={"rows":rows,"raw":raw,"kept":kept_map}
    plan=json.loads((args.matched/"declaration.json").read_text())["plan"]
    arrays=np.load(args.matched/"primary/primary-support.npz")
    results={}
    for event in plan["events"]:
        name=event["name"]
        prefix=name+"_MRZ_frozen_hourly_vs_primary_hourly_"
        t,frozen,fresh=(arrays[prefix+suffix] for suffix in ("times","first","second"))
        comparisons={}
        for duration,source in reconstructed.items():
            if ((t-source["first"])%900).any():
                raise ValueError("source clock not aligned")
            predicted=source["values"][(t-source["first"])//900]
            residual=frozen-predicted
            comparisons[duration]={"n":len(t),"max_absolute_difference":float(max(abs(residual))),
                "rmse":float(np.sqrt(np.mean(residual**2))),"within_0_01_uScm":int((abs(residual)<=.01).sum()),
                "removed_at_compared_hours":sum(int(time) not in data[duration]["kept"] for time in t),
                "residual_hours":[{"utc":int(t[i]),"frozen":float(frozen[i]),"fresh":float(fresh[i]),
                                   "reconstructed":float(predicted[i]),"fresh_flag":str(data[duration]["rows"].get(int(t[i]),{}).get("dataFlag","")).strip() or "blank"}
                                  for i in np.flatnonzero(abs(residual)>.01)]}
        removed=[int(time) for time in t if int(time) not in data["H"]["kept"]]
        rows=[]
        for time in removed:
            row=data["H"]["rows"][time]
            rows.append({"utc":time,"source_date":row["date"],"raw_hourly":data["H"]["raw"][time],
                "flag":str(row.get("dataFlag","")).strip() or "blank",
                "retained_by_same_500_threshold_on_15min":time in data["E"]["kept"],
                "raw_15min_neighbors":[data["E"]["raw"].get(time+offset) for offset in (-900,0,900)]})
        results[name]={"comparisons":comparisons,"fresh_vs_frozen_changed_hours":int((frozen!=fresh).sum()),
            "hourly_removed_flag_counts":dict(Counter(row["flag"] for row in rows)),
            "hourly_rejected_retained_at_15min":sum(row["retained_by_same_500_threshold_on_15min"] for row in rows),
            "removed_readings":rows}
    files=[Path(__file__),HERE/"audit_primary.py",HERE/"run.py",Path(cdec.__file__),Path(forecast.__file__),Path(model.__file__),args.primary/"manifest.json",
           args.matched/"primary/primary-support.npz",args.matched/"declaration.json"]
    run.save(args.out,{"schema":1,"classification":"Exploratory processing attribution after primary comparison, not a preregistered model intervention or new model score.",
        "pipeline":"Actual existing CDEC EC sensor screen:1..60000uS/cm and500uS/cm above/below both adjacent retained-range readings; then actual on_grid linear interpolation with6h maximum bridge and actual filled carry-forward. Evaluate original hourly stamps. Repeat the same threshold at15min only as a duration-dependence diagnostic.",
        "tolerance":"0.01uS/cm is an audit tolerance for the single-precision DSS input/output path, not a scientific skill threshold.",
        "events":results,"sha256":{str(file):run.sha(file) for file in files},
        "limits":"No original global observation-store snapshot or sensor maintenance log. Exact processing reconstruction supports a pipeline explanation without proving every rejected measurement is physical. Blank data flags are not QA approval. No source change or replay is performed."})
    print(json.dumps({name:{k:v for k,v in row.items() if k!="removed_readings"} for name,row in results.items()},indent=2))


if __name__=="__main__":
    main()
