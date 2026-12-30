"""Score all flume controls against the same pinned video evidence."""

import json
import sys
from dataclasses import asdict, replace
from pathlib import Path

import measure
import numpy as np
from control import controls
from crest import DAM, SILL, Config, bed, run
from measure import LOC, TIMES, digest
from score import AFTER, KEEP, first, metrics

HERE = Path(__file__).resolve().parent
OLD = measure.HERE
CASES = ("0", "45", "75")
PRIMARY = (
    "base",
    "gate",
    "wall",
    "head",
    "gate_wall",
    "gate_head",
    "wall_head",
    "combined",
)
UP = (LOC < SILL) & (LOC > DAM) & KEEP
REFLECT = (LOC < SILL) & KEEP


def setups():
    full = Config(0.12, True, True)
    arms = (
        Config(),
        Config(lift=0.12),
        Config(drag=True),
        Config(head=True),
        replace(full, head=False),
        replace(full, drag=False),
        replace(full, lift=0.0),
        full,
    )
    tests = dict(zip(PRIMARY, arms, strict=True))
    for label, change in (
        ("coarse", {"dx": 0.02}),
        ("fine", {"dx": 0.005}),
        ("half_step", {"scale": 0.5}),
        ("mean_hump", {"mean_bed": True}),
    ):
        for k in ("base", "combined"):
            tests[k + "_" + label] = replace(tests[k], **change)
    tests["combined_fast"] = replace(full, lift=0.08)
    tests["combined_slow"] = replace(full, lift=0.16)
    assert len(tests) == 18 and UP.sum() == 5 and AFTER.sum() == 4
    return tests


def sources(cache):
    ref = json.loads((OLD / "verified.json").read_text())
    for group in ("products", "scripts"):
        for key, expected in ref[group].items():
            assert digest(OLD / key) == expected
    # Support pinning the comparison to the old reference source when the live tree advances.
    if (cache / "shallow2d.rs").exists():
        measure.SOURCE = cache / "shallow2d.rs"
    data = measure.records(cache)
    return {
        str(round(1000 * r)): np.maximum(0.0, z - bed(LOC, r)) for r, z in data.items()
    }


def store(name, result):
    raw = (
        json.dumps(
            result, indent=2, ensure_ascii=False, allow_nan=False, sort_keys=True
        )
        + "\n"
    ).encode()
    dest = HERE / name
    if dest.exists():
        assert raw == dest.read_bytes(), name
    else:
        with dest.open("xb") as f:
            f.write(raw)


def score(y, p):
    row = metrics(y, p)
    err = p - y
    pe = 1000 * (p.max(axis=0) - y.max(axis=0))
    row.update(
        peak_bias_mm=float(pe[KEEP].mean()),
        upstream_peak_mae_mm=float(abs(pe[REFLECT]).mean()),
        beyond_peak_mae_mm=float(abs(pe[AFTER]).mean()),
        between_gate_and_crest_mm=float(1000 * abs(err[:, UP]).mean()),
        upstream_late_mm=float(1000 * abs(err[TIMES > 1][:, REFLECT]).mean()),
        all_peak_mae_mm=float(abs(pe).mean()),
        all_wet_errors=int(np.sum((p > 0.01) != (y > 0.01))),
    )
    return row


def local(y, p):
    return [
        {
            "x_cm": round(x * 100),
            "primary": bool(KEEP[j]),
            "n": len(a),
            "first_wet_observed_s": first(a),
            "first_wet_model_s": first(b),
            "peak_error_mm": float(1000 * (b.max() - a.max())),
            "first_peak_observed_s": float(TIMES[np.argmax(a)]),
            "first_peak_model_s": float(TIMES[np.argmax(b)]),
            "mae_mm": float(1000 * abs(b - a).mean()),
            "wet_errors": int(np.count_nonzero((a > 0.01) != (b > 0.01))),
        }
        for j, (x, a, b) in enumerate(zip(LOC, y.T, p.T, strict=True))
    ]


def match(record, old):
    for key, x in old.items():
        y = record[key]
        if x is None:
            assert y is None
        else:
            assert abs(x - y) < 1e-6, (key, x, y)


def summary(rows):
    if any("failed" in r for r in rows):
        return {"failed": True}
    labels = (
        "mae_mm",
        "peak_mae_mm",
        "all_mm",
        "beyond_mm",
        "beyond_peak_mae_mm",
        "arrival_sample_mae_s",
        "upstream_late_mm",
    )
    values = {
        k: float(np.mean([r["moving"][k] for r in rows]))
        if all(r["moving"][k] is not None for r in rows)
        else None
        for k in labels
    }
    values.update(
        wet_errors=sum(r["moving"]["wet_errors"] for r in rows),
        arrivals=sum(r["moving"]["both_arrived"] for r in rows),
        budget_m3=max(r["state"]["max_budget_m3"] for r in rows),
    )
    return values


def evaluate(cache):
    evidence = controls()
    data = sources(cache)
    old = json.loads((OLD / "scores.json").read_text())
    results = {}
    detail = {}
    overview = {}
    for test, c in setups().items():
        cases = {}
        results[test] = {"config": asdict(c), "cases": cases}
        if test in PRIMARY:
            detail[test] = {}
        flat = None
        for key in CASES:
            y = data[key]
            try:
                p, state = run(float(key) / 1000, c)
            except ArithmeticError as error:
                cases[key] = {"failed": str(error)}
                continue
            if key == "0":
                flat = p
            moving = score(y, p)
            cases[key] = {"moving": moving, "state": state}
            if flat is not None:
                omitted = score(y, flat)
                cases[key]["omit_hump"] = {
                    k: omitted[k]
                    for k in (
                        "mae_mm",
                        "peak_mae_mm",
                        "beyond_mm",
                        "beyond_peak_mae_mm",
                        "upstream_late_mm",
                    )
                }
            if test in PRIMARY:
                detail[test][key] = local(y, p)
            if test.startswith("base") and not c.mean_bed:
                anchor = test.removeprefix("base_")
                match(moving, old[anchor][key]["hll"]["moving"])
        overview[test] = summary(list(cases.values()))
        print(test, overview[test], flush=True)
    assert not overview["base"].get("failed")
    criteria = {}
    if not overview["combined"].get("failed"):
        for bed_key in CASES[1:]:
            for term in ("peak_mae_mm", "beyond_mm"):
                pair = [
                    results[k]["cases"][bed_key]["moving"][term]
                    for k in ("base", "combined")
                ]
                criteria[bed_key + "_" + term] = pair[1] < pair[0]
        for term in ("mae_mm", "arrival_sample_mae_s"):
            criteria["overall_" + term] = (
                overview["combined"][term] <= overview["base"][term]
            )
        criteria["all_arrivals"] = overview["combined"]["arrivals"] == 27
    store("scores.json", results)
    store("stations.json", detail)
    return {
        "controls": evidence,
        "overall": overview,
        "checks": criteria,
        "passed_all": bool(criteria) and all(criteria.values()),
        "prior_verified_sha256": digest(OLD / "verified.json"),
        "sha256": {
            k: digest(HERE / k)
            for k in (
                "crest.py",
                "control.py",
                "replay.py",
                "scores.json",
                "stations.json",
                "plan.md",
            )
        },
    }


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Enable assertions")
    store("verified.json", evaluate(Path(sys.argv[1])))
