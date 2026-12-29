"""Read-only checks of the frozen choices, observation support and RMS terms."""

import json
from hashlib import sha256
from pathlib import Path

import numpy as np

MAIN = ("surface", "candidate", "bisected")
MASKS = ("paired", "both_00")
FRESH = ("may", "august")
AUX = ("winter", "spring", "summer")


def digest(p):
    return sha256(Path(p).read_bytes()).hexdigest()


def load(p):
    return json.loads(Path(p).read_bytes())


def rmse(v):
    totals = v.sum(axis=2)
    assert np.all(totals[:, :, 0] > 0)
    return np.sqrt(totals[:, :, 3] / totals[:, :, 0])


def stable(x, y, record):
    diff = np.abs(x - y).max()
    equal = np.abs(x.mean(axis=0) - y.mean(axis=0)).max()
    assert abs(diff - record["max_site_difference_m"]) < 1.0e-9
    assert abs(equal - record["max_mean_difference_m"]) < 1.0e-9
    passed = diff < 0.05 and equal < 0.02
    assert passed == record["accepted"]
    return bool(passed)


def check_scores(x, targets, records):
    for name, grid in x.items():
        rms = rmse(grid)
        assert grid.shape == (len(targets), 2, 14, 4)
        for i, site in enumerate(targets):
            for j, clock in enumerate(MASKS):
                m = records[name]["stations"][site][clock]
                n, s, a, _q = grid[i, j].sum(axis=0)
                assert n == m["n"] and abs(s / n - m["bias"]) < 1.0e-10
                assert (
                    abs(a / n - m["mae"]) < 1.0e-10
                    and abs(rms[i, j] - m["rmse"]) < 1.0e-10
                )
        assert np.array_equal(grid[:, :, :, 0], x["current"][:, :, :, 0])


def comparison(x, trial, with_boundary=True):
    scores = {k: rmse(v) for k, v in x.items()}
    q = scores[trial]
    ok = True
    for ref in ("current", "span"):
        ok &= np.all(q.mean(axis=0) <= 0.99 * scores[ref].mean(axis=0))
        ok &= np.all(q <= 1.05 * scores[ref])
    if with_boundary:
        ok &= np.all(q.mean(axis=0) < scores["exterior"].mean(axis=0))
    return bool(ok)


def physical(row, base):
    y = row["hydraulics"]
    z = base["hydraulics"]
    ok = min(row["minimum_coverage"], row["minimum_strict_coverage"]) >= 0.9
    ok &= y["starts"] == z["starts"] and y["first_closed"] == z["first_closed"]
    ok &= y["net_storage_fraction_prism"] < 0.001 and y["max_abs_flow_shut_m3s"] < 0.01
    ok &= (
        min(y["worst_signed_power_w"], y.get("pool_worst_signed_power_w", 0.0)) >= -1.0
    )
    if "min_cell_volume_m3" in y:
        ok &= y["min_cell_volume_m3"] > 0 and y["n_steps_negative_cell"] == 0
        ok &= (
            y["max_absolute_local_sum_m3"] < 1
            and y["max_device_head_residual_m"] < 1.0e-8
        )
    else:
        ok &= y["min_pool_volume_m3"] >= 0 and y["min_channel_average_section_m2"] > 0
    return ok


def panels(record):
    post = record["diagnostic"]
    sites = record["sites"]
    assert len(sites) == (2 if post else 3)
    assert digest(record["moments"]) == record["sha256"]
    arrays = dict(np.load(record["moments"], allow_pickle=False))
    for key, step in record["steps"].items():
        assert digest(step["file"]) == step["sha256"]
        full = load(step["file"])
        x = {
            name.split("_", 1)[1]: v
            for name, v in arrays.items()
            if name.startswith(key + "_")
        }
        check_scores(x, sites, full)
        means = {name: round(100 * rmse(u)[:, 0].mean(), 3) for name, u in x.items()}
        print(record["period"], key, len(sites), "sites", means)
        if post:
            continue
        for name in MAIN:
            if name not in step:
                continue
            ok = physical(full[name], full["current"]) and comparison(x, name)
            assert ok == step[name]["passed"]
            robust = True
            for length in (1, 3):
                for j in range(15 - length):
                    short = {
                        k: np.delete(v, np.s_[j : j + length], axis=2)
                        for k, v in x.items()
                    }
                    robust &= comparison(short, name, False)
            assert robust == step[name]["robust"]
        if "spatial" in step:
            stable(rmse(x["candidate"]), rmse(x["bisected"]), step["spatial"])
    if post:
        return
    for family, testing in (
        ("surface", ["surface"]),
        ("channels", ["candidate", "bisected"]),
    ):
        state = record["families"][family]
        if not state["complete"]:
            assert not state["passed"]
            continue
        ok = all(
            r[name]["passed"] for name in testing for r in record["steps"].values()
        )
        for name in testing:
            ok &= stable(
                rmse(arrays["300_" + name]),
                rmse(arrays["150_" + name]),
                state["timestep"][name],
            )
        if family == "channels":
            ok &= all(t["spatial"]["accepted"] for t in record["steps"].values())
        assert state["passed"] == ok


def main():
    for filename in ("freeze.sha256", "requests.sha256"):
        for row in Path(filename).read_text().splitlines():
            h, file = row.split("  ", 1)
            assert Path(file).name == file and digest(file) == h
    src = load("sources.json")
    assert abs(src["bed_volume_m3"] - 2769778168.0) < 1.0
    assert src["opening"]["name"] == "coast_geometry"
    results = {k: True for k in ("surface", "channels")}
    for key in (*FRESH, *AUX):
        r = load(f"test-{key}.json")
        assert r["manifest"] == digest("freeze.sha256")
        assert r["period"] == key and r["diagnostic"] == (key in AUX)
        if "failure" in r:
            print(key, "unsupported", r["failure"])
        else:
            panels(r)
        if key in FRESH:
            for family in results:
                results[family] &= (
                    r.get("families", {}).get(family, {}).get("passed", False)
                )
    print("Two-window water-level criteria", results)


if __name__ == "__main__":
    main()
