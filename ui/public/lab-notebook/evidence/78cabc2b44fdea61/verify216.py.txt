"""Reproduce and verify isolated settling tests, numerical bounds and controls."""

import json
from equilibrium import setup
from trajectories import run, sha, save, HERE, THETA


def range_of(values):
    v = list(values)
    return [min(v), max(v)]


def summary(group, pool):
    exact = [r["continuous"] for r in group]
    result = dict(
        size=len(group),
        settled=sum(t["head"] == 0 for t in exact),
        settle_seconds=range_of(t["settling_seconds"] for t in exact),
        volume=range_of(t["volume"] for t in exact),
        peak_timing_disagreement=max(
            max(abs(t["settling_error"]), abs(t["elapsed_error"])) for t in exact
        ),
        peak_budget_disagreement=max(abs(t["water_mismatch"]) for t in exact),
    )
    for label in ["stored", "recomputed", "implicit"]:
        tests = [r[label] for r in group]
        assert all(abs(t["residual"]) < 1.0e-6 for t in tests)
        theta = 1.0 if label == "implicit" else THETA
        # At zero head the new flow vanishes. The sign of the residual
        # determines the side of the monotone discrete root.
        for r, s in zip(group, tests, strict=True):
            q0 = r["prior_total"] if label == "stored" else r["projected"]
            gap = pool.delta(r["boundary"], r["prior_head"], 0.0)
            assert q0 * gap >= 0.0
            crossing = r["dt"] * (1.0 - theta) * abs(q0) > abs(gap)
            assert s["sign_reversed"] == crossing
        result[label] = dict(
            reversals=sum(t["sign_reversed"] for t in tests),
            opposing_weights=range_of(t["opposing_weights"] for t in tests),
            abs_flow_error=range_of(abs(t["closed_end_error"]) for t in tests),
            abs_water_error=range_of(abs(t["storage_error"]) for t in tests),
            peak_balance_residual=max(abs(t["residual"]) for t in tests),
        )
    return result


def check():
    target = HERE / "trajectories.json"
    assert (
        sha(target)
        == "58921c968bb64680ab074d98cd6f5f43ac86d73764747663f7164200677bc02b"
    )
    result = run()
    assert json.loads(target.read_bytes()) == result
    pool, _ = setup()
    s = {label: summary(result[label], pool) for label in ["full", "small", "controls"]}
    for label in ["full", "small", "controls"]:
        data = s[label]
        assert data["peak_timing_disagreement"] < 1.0e-7
        assert data["peak_budget_disagreement"] < 1.0e-6
        n = 6 if label != "controls" else 8
        assert data["stored"]["reversals"] == data["recomputed"]["reversals"] == n
        assert data["implicit"]["reversals"] == 0
        if label != "controls":
            assert data["settled"] == 6
    zero = result["controls"][0]
    assert zero["prior_head"] == 0.0
    for key in ("stored", "recomputed", "implicit", "continuous"):
        assert zero[key]["volume"] == zero[key]["inflow"] == zero[key]["head"] == 0.0
    ordinary = []
    for r in result["ordinary"]:
        assert r["reference"]["settling_seconds"] > 150
        values = {}
        for theta in (THETA, 1.0):
            tests = [v for v in r["refinements"] if v["theta"] == theta]
            losses = [abs(v["storage_error"]) for v in tests]
            assert [v["n"] for v in tests] == [1, 2, 4, 8, 16, 32]
            assert all(a > b for a, b in zip(losses, losses[1:]))
            assert all(v["head"] * r["start"] > 0.0 for v in tests)
            assert max(abs(v["budget"]) for v in tests) < 1.0e-6
            values[str(theta)] = losses
        assert all(a < b for a, b in zip(values["0.6"], values["1.0"], strict=True))
        ordinary.append(dict(head=r["start"], absolute_storage_errors=values))
    files = {
        p.name: sha(p)
        for p in sorted(HERE.iterdir())
        if p.is_file() and p.name != "checks.json"
    }
    save(
        "checks.json",
        dict(
            summary=s,
            ordinary=ordinary,
            files=files,
            zero="unchanged",
            sign_rule="Matched all 23 reduced cases for each of three discrete balances.",
        ),
    )
    for label, v in s.items():
        print(
            label,
            v["peak_timing_disagreement"],
            v["peak_budget_disagreement"],
            *(
                v[m]["peak_balance_residual"]
                for m in ["stored", "recomputed", "implicit"]
            ),
        )
    print("Reproduced 23 intervals and 24 time-refinement cases.")


if __name__ == "__main__":
    check()
