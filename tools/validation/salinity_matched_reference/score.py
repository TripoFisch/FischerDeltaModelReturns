"""Score frozen matched reference panels; preserve support and every local harm."""
from __future__ import annotations

import argparse
import importlib.util
import json
from pathlib import Path

import numpy as np


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    value = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(value)
    return value


HERE = Path(__file__).resolve().parent
run = load(HERE/"run.py", "salinity_matched_reference_run")
metrics = load(HERE.parent/"salinity_attribution/metrics.py", "salinity_matched_reference_metrics")


def evaluate(t, observed, branches, flow):
    mask = np.isfinite(observed) & (observed >= 0)
    for values in branches.values():
        mask &= np.isfinite(values) & (values >= 0)
    origin = int(t[0])-900
    regimes = {"days_1_3": t <= origin+3*86400, "days_4_7": (t>origin+3*86400)&(t<=origin+7*86400),
        "days_8_14": t>origin+7*86400, "positive_channel_flow": flow>1, "negative_channel_flow": flow < -1,
        "slack_channel_flow": abs(flow)<=1}
    result = {"common_samples": int(mask.sum()), "expected_samples": len(t),
        "observed_valid_samples": int((np.isfinite(observed)&(observed>=0)).sum()),
        "candidate_valid_samples": {k:int((np.isfinite(v)&(v>=0)).sum()) for k,v in branches.items()},
        "branches": {k:{**metrics.errors(v[mask],observed[mask]), "tidal":metrics.tidal(t[mask],v[mask],observed[mask])}
                     for k,v in branches.items()}, "regimes": {}, "days": []}
    for key, selected in regimes.items():
        keep = mask&selected
        result["regimes"][key] = {"common_samples":int(keep.sum()),
            "branches":{k:metrics.errors(v[keep],observed[keep]) for k,v in branches.items()}}
    for day in range(14):
        keep = mask & (t>origin+day*86400) & (t<=origin+(day+1)*86400)
        row = {"window_day":day+1,"common_samples":int(keep.sum()),"accepted":bool(keep.sum()>=48)}
        if row["accepted"]:
            row.update({"observed":float(observed[keep].mean()),"means":{k:float(v[keep].mean()) for k,v in branches.items()}})
        result["days"].append(row)
    result["daily"] = aggregate({"station":result},["station"],list(branches))
    return result,mask


def aggregate(rows, names, branches):
    result = {}
    for branch in branches:
        observed, modeled = [], []
        for name in names:
            for day in rows[name]["days"]:
                if day["accepted"]:
                    observed.append(day["observed"])
                    modeled.append(day["means"][branch])
        observed,modeled = np.asarray(observed),np.asarray(modeled)
        positive=observed>0
        result[branch]={"daily_mean":metrics.errors(modeled,observed),
            "relative_daily_mae":float(np.mean(abs(modeled[positive]-observed[positive])/observed[positive])) if positive.any() else None,
            "relative_n":int(positive.sum())}
    return result


def harms(rows, baseline, candidate):
    changes, daily = [], []
    for name,row in rows.items():
        a,b=row["daily"][baseline]["daily_mean"],row["daily"][candidate]["daily_mean"]
        if a["n"]:
            delta=b["mae"]-a["mae"]
            changes.append({"station":name,"candidate_minus_baseline_daily_mae":delta,
                "verdict":"improved" if delta<0 else "worse" if delta>0 else "tied"})
        for day in row["days"]:
            if day["accepted"]:
                delta=abs(day["means"][candidate]-day["observed"])-abs(day["means"][baseline]-day["observed"])
                daily.append({"station":name,"day":day["window_day"],"candidate_minus_baseline_absolute_error":delta})
    return {"baseline":baseline,"candidate":candidate,"station_changes":changes,"daily_changes":daily,
        "station_counts":{label:sum(r["verdict"]==label for r in changes) for label in ("improved","worse","tied")},
        "daily_counts":{"improved":sum(r["candidate_minus_baseline_absolute_error"]<0 for r in daily),
                        "worse":sum(r["candidate_minus_baseline_absolute_error"]>0 for r in daily),
                        "tied":sum(r["candidate_minus_baseline_absolute_error"]==0 for r in daily)}}


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out",type=Path,required=True)
    args=parser.parse_args()
    declaration=json.loads((args.out/"declaration.json").read_text())
    plan=declaration["plan"]
    signature=run.digest(declaration)
    complete=json.loads((args.out/"complete.json").read_text())
    if complete["signature"]!=signature or not complete["compatibility_passed"]:
        raise ValueError("extraction incomplete or provenance changed")
    if run.sha(args.out/"compatibility.json")!=declaration["compatibility_sha256"]:
        raise ValueError("compatibility receipt changed")
    for file,expected in declaration["sha256"].items():
        if run.sha(file)!=expected:
            raise ValueError(f"source/input changed: {file}")
    results,support={},{}
    for event in plan["events"]:
        name=event["name"]
        receipt=json.loads((args.out/(name+".json")).read_text())
        if receipt["signature"]!=signature or run.sha(args.out/(name+".npz"))!=receipt["trace_sha256"]:
            raise ValueError("matched trace receipt mismatch")
        panels={}
        with np.load(args.out/(name+".npz")) as arrays:
            t=arrays["times"]
            if not np.array_equal(t,np.arange(run.stamp(event["origin"])+900,run.stamp(event["end"])+1,900)):
                raise ValueError("time support changed")
            for key in plan["panels"]["model_only"]+["archive_flow"]:
                if not np.isfinite(arrays[key]).all():
                    raise ValueError("model or regime missingness cannot censor observations")
            support[name+"_times"]=t
            for panel,names in plan["panels"].items():
                rows,masks={},[]
                for j,station in enumerate(plan["stations"]):
                    rows[station],mask=evaluate(t,arrays["observed"][:,j],{key:arrays[key][:,j] for key in names},arrays["archive_flow"][:,j])
                    masks.append(mask)
                support[name+"_"+panel+"_mask"]=np.column_stack(masks)
                comparisons=[harms(rows,"raw_qual",candidate) for candidate in names if candidate!="raw_qual"]
                comparisons += [harms(rows,"archive_prescribed","ec_free")]
                panels[panel]={"stations":rows,"all_stations":aggregate(rows,plan["stations"],names),
                    "regions":{key:aggregate(rows,stations,names) for key,stations in plan["fixed_groups"].items()},
                    "comparisons":comparisons}
        results[name]={"event":event,"panels":panels}
    np.savez_compressed(args.out/"shared-support.npz",**support)
    output={"schema":1,"signature":signature,"classification":plan["classification"],"limitations":plan["limitations"],
        "code_sha256":{str(p):run.sha(p) for p in [Path(__file__),HERE.parent/"salinity_attribution/metrics.py"]},
        "support_sha256":run.sha(args.out/"shared-support.npz"),"events":results}
    run.save(args.out/"results.json",output)
    print(json.dumps({name:{panel:value["all_stations"] for panel,value in row["panels"].items()} for name,row in results.items()},indent=2))


if __name__=="__main__":
    main()
