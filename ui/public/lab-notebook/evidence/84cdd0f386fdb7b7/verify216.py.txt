"""Repeat the registered calculations, then verify specific errors and thresholds."""

import json
import balance, case216, slopes
from case216 import HERE, sha, save
from equilibrium import setup

DIGEST = {
    "states.json": "15aaa3f25e5d73ced89d0852c0acb42d68df657c8648ab10dc00ee33048455b1",
    "slopes.json": "78a859e4e808134c58dc20b88c43f12caf2cb825e7d5d69acd3b572c5b17f275",
    "balance.json": "ef38b7e8a639f5dc4bd1b5bc8fe4e008436767e3dbd5c5ec918dd8d82770a7b4",
}


def stats(items, key):
    x = [r[key] for r in items]
    return [min(x), max(x)]


def group(lst):
    properties = {}
    for group in ["methods", "updates"]:
        if group not in lst[0]:
            continue
        props = {}
        for method in lst[0][group]:
            records = [r[group][method] for r in lst]
            props[method] = dict(
                passing=sum(r["passed"] for r in records),
                max_abs={
                    col: max(abs(r[col]) for r in records)
                    for col in (
                        "opening_error",
                        "net_error",
                        "device_error",
                        "closure",
                        "head_error",
                        "law_after_rounding",
                        "rounded_stage_closure",
                    )
                },
            )
            if group == "methods":
                props[method]["iterations"] = stats(records, "iterations")
        properties[group] = props
    return dict(
        size=len(lst),
        reversals=sum(r["reversed"] for r in lst),
        rounded_closure=stats(lst, "rounded_closure_min"),
        **properties,
    )


def verify():
    case216.pinned()
    assert all(sha(HERE / k) == v for k, v in DIGEST.items())
    case216.run()
    slopes.run()
    balance.run()
    assert all(sha(HERE / k) == v for k, v in DIGEST.items())
    pool, cases = setup()
    data = json.loads((HERE / "balance.json").read_bytes())
    failed = json.loads((HERE / "slopes.json").read_bytes())
    recorded = data["historical"]
    full = [a["full"] for a in recorded]
    retry = [a["small"] for a in recorded]
    controls = data["controls"]
    assert len(full) == len(retry) == len(failed) == 6 and len(controls) == 11
    ablations = []
    for case, trial, result in zip(cases, failed, full, strict=True):
        old = case["prior"]
        b = case["boundary"]
        expected = [i for i, d in enumerate(pool.devices) if b > d[2]]
        assert expected == [0, 3, 4, 5]
        test = trial["ablation"]
        assert (
            not test["original"]["full"]["success"]
            and not test["relative"]["full"]["success"]
        )
        assert (
            test["diagnostic"]["full"]["success"]
            and test["relative_diagnostic"]["full"]["success"]
        )
        assert (
            result["reversed"]
            and result["prior_total"] > 0
            and result["reference_head"] > 0
        )
        ratio = -sum(result["reference_inflow"]) / result["prior_total"]
        ref = result["reference_inflow"]
        seq = test["original"]["full"]
        miss = [a - b for a, b in zip(seq["final_opening"], ref, strict=True)]
        assert miss[0] * miss[1] < 0 and miss[2] == 0.0
        assert abs(sum(miss)) < max(map(abs, miss)) / 100
        rounding_change = (
            test["relative"]["full"]["last_change"] / seq["last_change"] - 1
        )
        ablations.append(
            dict(
                dt=case["dt"],
                tol=case["tol"],
                supported_active=expected,
                missed_inflow=miss,
                net_miss=sum(miss),
                new_old_ratio=ratio,
                relative_change_of_40th_update=rounding_change,
                reference_storage_m3=pool.delta(
                    b, old[0] - b, result["reference_head"]
                ),
                unmodified_floor=seq["last_change"],
                unfloored_updates=test["diagnostic"]["full"]["steps"],
            )
        )
    summary = {
        key: group(rows)
        for key, rows in [("full", full), ("retry", retry), ("control", controls)]
    }
    for g in summary.values():
        for m in ("transformed", "relative"):
            assert g["methods"][m]["passing"] == g["size"]
    assert summary["full"]["methods"]["direct"]["passing"] == 0
    assert summary["full"]["updates"]["diagnostic"]["passing"] == 3
    assert summary["control"]["methods"]["direct"]["passing"] == 7
    assert [row["native"]["1e-08"]["status"] for row in controls].count("failed") == 2
    assert all(row["native"]["0.0001"]["status"] == "one" for row in controls)
    assert all(
        row["reference_head"] == 0 and max(map(abs, row["reference_inflow"])) == 0
        for row in controls
        if row["prior_head"] == 0
    )
    assert sum(row["prior_head"] == 0 for row in controls) == 1
    assert all(
        not row["reversed"] and row["native"]["1e-08"]["opening_error"] < 1e-8
        for row in controls
        if abs(row["prior_head"]) > 0.01
    )
    assert sum(abs(row["prior_head"]) > 0.01 for row in controls) == 2
    # At exactly equal heads the open rows of the test without a floor
    # are singular. Retain this counterexample alongside the other results.
    zero = controls[0]
    assert zero["prior_head"] == 0.0
    b = zero["boundary"]
    try:
        slopes.iterate(
            pool, b, [b] + [0.0] * 11 + [pool.volume(b)], 150, 1.0e-8, True, 0.0
        )
    except ArithmeticError as err:
        assert "singular" in str(err)
    else:
        raise AssertionError("Unfloored test must guard zero flow")
    numerical = dict(
        ulp_m=stats(full, "one_ulp"),
        first_nonzero_flow_m3s=stats(full, "first_above_flow"),
        retry_native_max_flow_m3s=max(t["diagnostic_disagreement"] for t in failed),
        unguarded_equal_head="singular",
        new_old_magnitude=stats(ablations, "new_old_ratio"),
        storage_delta_m3=stats(ablations, "reference_storage_m3"),
        maximum_relative_last_change=max(
            abs(r["relative_change_of_40th_update"]) for r in ablations
        ),
    )
    files = {
        f.name: sha(f)
        for f in sorted(HERE.iterdir())
        if f.is_file() and f.name != "checks.json"
    }
    save(
        dict(summary=summary, sensitivity=ablations, numerical=numerical, files=files),
        "checks.json",
    )
    print("Verified", numerical)
    return summary


if __name__ == "__main__":
    verify()
