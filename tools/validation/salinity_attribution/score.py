"""Score the fixed attribution experiment; descriptive fits never alter forecasts."""
from __future__ import annotations
import argparse
import importlib.util
import json
from pathlib import Path

import numpy as np


def load(filename, name):
    spec = importlib.util.spec_from_file_location(name, Path(__file__).with_name(filename))
    value = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(value)
    return value


run = load("run.py", "salinity_attribution_replay")
metrics = load("metrics.py", "salinity_attribution_metrics")


def summary(station_rows, names, branches):
    result = {}
    for branch in branches:
        daily_errors, relative = [], []
        for station in names:
            for day in station_rows[station]["days"]:
                if day["accepted"]:
                    error = day["means"][branch] - day["observed"]
                    daily_errors.append(error)
                    if day["observed"] > 0:
                        relative.append(abs(error)/day["observed"])
        result[branch] = {"daily_mean": metrics.errors(np.asarray(daily_errors),np.zeros(len(daily_errors))),
            "relative_daily_mae": float(np.mean(relative)) if relative else None, "relative_n": len(relative)}
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out",type=Path,required=True)
    args=parser.parse_args()
    declaration=json.loads((args.out/"declaration.json").read_text())
    run.unchanged(declaration["sha256"])
    plan=declaration["plan"]
    signature=run.digest(declaration)
    branch_names=plan["reference_variants"]+plan["sensitivity_variants"]
    results, support, receipts={}, {}, {}
    for event in plan["events"]:
        name=event["name"]
        receipt_path=args.out/(name+".json")
        receipt=json.loads(receipt_path.read_text())
        if receipt["signature"]!=signature or run.sha(receipt_path.with_suffix(".npz"))!=receipt["trace_sha256"]:
            raise ValueError("event receipt/trace provenance mismatch")
        if not receipt["ec_free_pointwise_parity"] or not receipt["observations_equal"]:
            raise ValueError("reference parity failed")
        if any(row["normalized_residual"]>1e-6 for row in receipt["branches"].values()):
            raise ValueError("physical ledger gate failed")
        receipts[name]={"receipt_sha256":run.sha(receipt_path),"trace_sha256":receipt["trace_sha256"],
                        "cpu_s":receipt["cpu_s"],"wall_s":receipt["wall_s"],"gates_passed":True}
        with np.load(receipt_path.with_suffix(".npz")) as arrays:
            t=arrays["times"]
            expected=np.arange(run.stamp(event["origin"])+900,run.stamp(event["end"])+1,900)
            if not np.array_equal(t,expected):
                raise ValueError("changed or incomplete quarter-hour timestamps")
            if any(not np.isfinite(arrays[key]).all() for key in branch_names+["archive_flow","own_flow","boundary_source"]):
                raise ValueError("nonfinite model/flow/source values; do not improve support by censoring candidates")
            station_rows={}
            event_mask=[]
            for j,station in enumerate(plan["stations"]):
                branches={key:arrays[key][:,j] for key in branch_names}
                row,mask=metrics.evaluate(t,arrays["observed"][:,j],branches,arrays["archive_flow"][:,j])
                row["water_path_flow_difference"]=metrics.errors(arrays["own_flow"][mask,j],arrays["archive_flow"][mask,j])
                row["water_path_flow_difference"]["interpretation"]="Own path minus archived path, m3/s; neither array is an independent observation."
                station_rows[station]=row
                event_mask.append(mask)
            boundary_mask=np.isfinite(arrays["boundary_observed"])&(arrays["boundary_observed"]>=0)
            boundary=metrics.errors(arrays["boundary_source"][boundary_mask],arrays["boundary_observed"][boundary_mask])
            boundary["available_grid_samples"]=len(t)
            boundary["classification"]="Ingestion consistency against reused MRZ source observations, not independent boundary-chemistry validation."
            results[name]={"event":event,"stations":station_rows,"boundary_check":boundary,
                "all_stations":summary(station_rows,plan["stations"],branch_names),
                "regions":{region:summary(station_rows,names,branch_names) for region,names in plan["fixed_groups"].items()}}
            support[name+"_times"]=t
            support[name+"_mask"]=np.column_stack(event_mask)
            support[name+"_boundary_mask"]=boundary_mask
    np.savez_compressed(args.out/"diagnostic-support.npz",**support)
    output={"schema":1,"signature":signature,"classification":plan["classification"],
        "limitations":plan["limitations"],"diagnostic_methods":plan["diagnostics"],
        "code_sha256":{p:run.sha(Path(__file__).with_name(p)) for p in ("score.py","metrics.py")},
        "support_sha256":run.sha(args.out/"diagnostic-support.npz"),"events":results,"receipts":receipts}
    run.save(args.out/"results.json",output)
    print(json.dumps({key:value["all_stations"] for key,value in results.items()},indent=2))


if __name__=="__main__":
    main()
