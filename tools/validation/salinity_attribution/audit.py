"""Reconstruct scored arithmetic and reference parity without importing the scorer."""
import argparse
import hashlib
import json
from pathlib import Path

import numpy as np


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    for name in ("results","traces","reference","out"):
        parser.add_argument("--"+name,type=Path,required=True)
    args=parser.parse_args()
    result=json.loads(args.results.read_text())
    support_path=args.traces/"diagnostic-support.npz"
    assert sha(support_path)==result["support_sha256"]
    support=np.load(support_path)
    rows=daily=parity=0
    largest=0.
    largest_budget=0.
    for event,data in result["events"].items():
        trace_path=args.traces/(event+".npz")
        receipt_path=trace_path.with_suffix(".json")
        receipt=json.loads(receipt_path.read_text())
        assert sha(trace_path)==receipt["trace_sha256"]==result["receipts"][event]["trace_sha256"]
        assert sha(receipt_path)==result["receipts"][event]["receipt_sha256"]
        assert receipt["signature"]==result["signature"]
        base_mass=receipt["branches"]["ec_free"]["check"]["mass_start"]
        for branch,r in receipt["branches"].items():
            check=r["check"]
            residual=check["mass_end"]-check["mass_start"]-check["in"]+check["out"]-check.get("assimilated",0.)
            scale=max(1.,abs(check["mass_start"])+abs(check["in"])+abs(check["out"])+abs(check.get("assimilated",0.)))
            assert abs(residual-check["unaccounted"])<=1e-12*scale
            largest_budget=max(largest_budget,abs(residual)/scale)
            if branch.startswith("initial_"):
                factor=.9 if branch.endswith("low") else 1.1
                assert np.isclose(check["mass_start"],factor*base_mass,rtol=1e-12,atol=1e-8)
                assert np.isclose(r["experimental_initial_inventory_increment"],(factor-1)*base_mass,rtol=1e-12,atol=1e-8)
        with np.load(trace_path) as trace, np.load(args.reference/(event+".npz")) as reference:
            for j,(station,station_rows) in enumerate(data["stations"].items()):
                reference_j=reference["station_names"].tolist().index(station)
                for branch in ("ec_free","ec_once","kappa_free","kappa_once","consistent_free","consistent_once"):
                    assert np.array_equal(trace[branch][:,j],reference[branch][:,reference_j])
                    parity+=1
                observed=trace["observed"][:,j]
                assert np.array_equal(observed,reference["verification"][:,reference_j],equal_nan=True)
                mask=np.isfinite(observed)&(observed>=0)
                for branch in station_rows["branches"]:
                    assert np.isfinite(trace[branch][:,j]).all()
                assert np.array_equal(mask,support[event+"_mask"][:,j])
                assert mask.sum()==station_rows["common_samples"]
                for branch,scores in station_rows["branches"].items():
                    err=trace[branch][mask,j]-observed[mask]
                    computed={"mae":float(abs(err).mean()),"rmse":float(np.sqrt((err*err).mean())),
                        "bias":float(err.mean()),"centered_rmse":float(np.std(err))}
                    for key,value in computed.items():
                        largest=max(largest,abs(value-scores[key]))
                        assert np.isclose(value,scores[key],rtol=1e-12,atol=1e-10)
                    assert np.isclose(scores["rmse"]**2,scores["bias"]**2+scores["centered_rmse"]**2,rtol=1e-12,atol=1e-8)
                    rows+=1
                origin=trace["times"][0]-900
                for day in station_rows["days"]:
                    k=day["window_day"]
                    selected=mask&(trace["times"]>origin+(k-1)*86400)&(trace["times"]<=origin+k*86400)
                    assert day["common_samples"]==selected.sum()
                    assert day["accepted"]==bool(selected.sum()>=48)
                    if day["accepted"]:
                        assert day["observed"]==float(observed[selected].mean())
                        for branch,value in day["means"].items():
                            assert value==float(trace[branch][selected,j].mean())
                            daily+=1
                for kind in ("boundary","initial"):
                    response=(trace[kind+"_high"][mask,j]-trace[kind+"_low"][mask,j])/2
                    assert np.isclose(np.sqrt((response**2).mean()),station_rows["sensitivity"][kind]["rms_response_to_10pct"],rtol=1e-12)
            for branch,scores in data["all_stations"].items():
                errors=[d["means"][branch]-d["observed"] for s in data["stations"].values() for d in s["days"] if d["accepted"]]
                assert len(errors)==scores["daily_mean"]["n"]
                assert np.isclose(np.mean(np.abs(errors)),scores["daily_mean"]["mae"],rtol=1e-12)
            actual_boundary=np.isfinite(trace["boundary_observed"])&(trace["boundary_observed"]>=0)
            assert np.array_equal(actual_boundary,support[event+"_boundary_mask"])
            assert int(actual_boundary.sum())==data["boundary_check"]["n"]
    assert largest_budget<=1e-6
    output={"status":"passed","signature":result["signature"],"result_sha256":sha(args.results),
        "station_variant_rows":rows,"accepted_daily_model_means":daily,"exact_reference_station_series":parity,
        "largest_score_absolute_difference":largest,"largest_recomputed_network_relative_residual":largest_budget,
        "scope":"Independent arithmetic implementation: masks, errors/MSE identity, daily means and aggregates, baseline/reference arrays, paired-response RMS, origin additions and network ledgers. Does not independently rerun the physics or establish causal attribution; phase algorithm covered by synthetic tests, not re-derived here."}
    args.out.write_text(json.dumps(output,indent=2,allow_nan=False)+"\n")
    print(json.dumps(output,indent=2))


if __name__=="__main__":
    main()
