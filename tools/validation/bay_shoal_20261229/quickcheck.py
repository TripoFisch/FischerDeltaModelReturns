"""Offline audit with the original forecast timing index, Python and NumPy."""

import json
import runpy
from hashlib import sha256
from pathlib import Path

import numpy as np


def load(key):
    return json.loads(Path(key + ".json").read_bytes())


def check_file(path, digest):
    assert sha256(Path(path).read_bytes()).hexdigest() == digest, path


def checks():
    count = 0
    for ledger in Path().glob("*.sha256"):
        for line in ledger.read_text().splitlines():
            digest, path = line.split("  ", 1)
            assert Path(path).name == path
            check_file(path, digest)
            count += 1
    print(count, "frozen sources and data receipts verified.")
    runpy.run_path("../bay_prism_20261229/quickcheck.py")["scores"]()


def account():
    d = load("outflow-audit")
    assert d["dayflow"]["n"] == 1004
    assert d["dayflow"]["outside_two_cfs"] == 0
    assert d["freeport"]["approved_quarter_hours"] == 24846
    raw = load("outflow-pairs")["rows"]
    table = load("outflow-comparison")
    solver = load("budget-daily")
    check_file("budget-errors.npz", solver["sha256"])
    bank = dict(np.load("budget-errors.npz", allow_pickle=False))
    for clock, t in table.items():
        assert not t["proxy_pass"] and t["common_days"] == 258
        for n, items in t["days"].items():
            ar = np.asarray([r[4:] for r in raw[clock] if r[1] == int(n)], float)
            np.testing.assert_allclose(
                ar[:, 0], ar[:, 1] + ar[:, 2], rtol=0, atol=1.0e-9
            )
            for j, column in enumerate(
                ("freeport_minus_out", "freeport_minus_sac", "sac_minus_out")
            ):
                obs = items["all"][column]
                assert obs["n"] == len(ar)
                check_error(obs, ar[:, j])
            if n == "1":
                for dt in (0, 1):
                    val = bank[clock + "_" + str(dt)]
                    np.testing.assert_allclose(ar[:, 0], val[:, 0])
                    for k, band in enumerate(solver["bands"]):
                        mask = bank[clock + "_masks"][k]
                        report = solver["clocks"][clock][str(dt)][band]
                        assert mask.sum() == report["target_n"]
                        for j, label in enumerate(solver["columns"]):
                            check_error(report["metrics"][label], val[mask, j])
                        if dt == 0 and band in ("low", "high"):
                            sig = 1.0 if band == "low" else -1.0
                            assert np.all(sig * val[mask, 0] > 0)
    print(
        "Two Freeport clocks, component additions, two delays and both quartiles verified."
    )


def check_error(record, err):
    assert record["n"] == err.size
    assert abs(err.mean() - record["bias_m3s"]) < 1.0e-8
    assert abs(np.sqrt((err**2).mean()) - record["rmse_m3s"]) < 1.0e-8
    assert abs(abs(err).mean() - record["mae_m3s"]) < 1.0e-8


def latency():
    t = load("supply")
    check_file("supply-errors.npz", t["sha256"])
    raw = dict(np.load("supply-errors.npz", allow_pickle=False))
    gap = raw["dates"].astype("datetime64[D]").astype(int)
    o = raw["origin"]
    assert np.all(gap[o + 14] - gap[o - 27] == 41)
    assert (len(gap), len(o)) == (1004, 922)
    assert np.array_equal(raw["age"], [0, 2, 7])
    for k, l in enumerate(raw["age"]):
        daily = raw["earlier"][:, k, :]
        now = o - l
        for i, origins in enumerate(daily):
            if np.any(origins < 0):
                assert np.all(origins == -1)
                assert np.array_equal(raw["delta"][i, k, 0], raw["delta"][i, k, -1])
            else:
                assert len(np.unique(origins)) == 5
                assert np.all(gap[origins + 14 + l] - gap[origins - 6] == 20 + l)
                assert np.all(gap[origins + 14 + l] < gap[now[i] - 6])
    for y, items in t["years"].items():
        ix = np.flatnonzero(np.char.startswith(raw["dates"][o], y))
        for group, src in (("all", ix), ("disjoint", ix[::14])):
            for k, lag in enumerate(raw["age"]):
                results = items[group][str(lag)]
                assert len(src) == results["n"]
                for j, model in enumerate(raw["cases"]):
                    e = raw["delta"][src, k, j]
                    row = results["scores"][str(model)]
                    check_error(row["all"], e)
                    assert raw["wrong"][src, k, j].sum() == row["all"]["wrong_sign"]
                    for day in range(1, 15):
                        check_error(row["through_" + str(day)], e[:, :day])
                        check_error(row["lead_" + str(day)], e[:, day - 1])
    print(
        "Recomputed daily and cumulative flow-account errors on",
        len(o),
        "starts. Earlier paths clear all latency checks.",
    )


def stress():
    index = load("stress-inputs")
    np.testing.assert_allclose(
        index["analytic"]["expected"], index["analytic"]["computed"], rtol=1.0e-11
    )
    methods = load("admissible")
    assert all(methods.values())
    for key in methods:
        for epoch in ("2020", "2022"):
            t = load(f"trial-{epoch}-{key}")
            check_file(t["file"], t["sha256"])
            assert t["admissible"]
            check_file(f"residual-{epoch}-{key}.json", t["residual_sha256"])
            assert max(t["residuals"].values()) < 1.0e-7
            assert t["iterations"][-1]["rate_mismatch"] < 0.001
            assert (
                max(
                    t["iterations"][-1]["relative_dissipation_mismatch"],
                    t["shifted"]["relative_dissipation_mismatch"],
                )
                < 0.005
            )
    results = load("cross-tests")
    for water in results["levels"].values():
        assert water["compound"]["parts"]["admissible"]
        assert not water["compound"]["control"]["admissible"]
    rows = [
        item["compound"]
        for values in results["currents"].values()
        for item in values.values()
        if "compound" in item and item["compound"]["parts"]["eligible"]
    ]
    print(
        "Forecast windows",
        len(results["levels"]),
        "supported meter and year records",
        len(rows),
    )
    print(
        "Passing meter records versus prior physical method",
        sum(int(m["parts"]["passes"]) for m in rows),
        "versus mixed point method",
        sum(int(m["mixed"]["passes"]) for m in rows),
    )


if __name__ == "__main__":
    checks()
    account()
    latency()
    stress()
