"""Read-only audit with Python and NumPy. Run from this study directory."""

import json
from collections import defaultdict
from hashlib import sha256
from pathlib import Path

import numpy as np


def data(name):
    return json.loads(Path(f"{name}.json").read_bytes())


def check_files():
    total = 0
    for name in ("locked", "tank", "verification", "evidence"):
        for line in Path(name + ".sha256").read_text(encoding="utf-8").splitlines():
            h, fn = line.split("  ")
            assert Path(fn).name == fn
            assert sha256(Path(fn).read_bytes()).hexdigest() == h, fn
            total += 1
    print(total, "file identities verified")


def field():
    obj = data("completion")
    mid = np.array([np.mean(v["field_interval"]) for v in obj["data"]]).reshape(3, 2)
    for tests in obj["controls"].values():
        e = np.array(tests["values"]) - mid
        assert np.allclose(e, tests["signed_error_matrix"])
        for key, x in [("all", e), ("ebb", e[:, 0]), ("flood", e[:, 1])]:
            assert np.isclose(np.sqrt(np.mean(x * x)), tests[key]["rmse"], atol=1e-12)
            assert np.isclose(np.mean(abs(x)), tests[key]["mae"], atol=1e-12)
    print("M1001 physical and field comparisons checked")


def tank():
    a = data("aperture")
    pts = a["points"]
    assert len(pts) == 25
    for check in a["diagnostics"]:
        assert check["max_endpoint_stage_drift_m"] < 1.0e-6
        assert check["max_energy_residual_fraction"] < 1.0e-7
        assert check["max_volume_residual_m3"] < 1.0
    for groups in a["responses"].values():
        for name in ("80000", "90000", "100000"):
            panel = groups[name]
            assert not panel.get("sensitive_rows")
            for tag, select in [
                ("ebb", "direction"),
                ("flood", "direction"),
                ("discharge", "method"),
                ("stage_rate", "method"),
            ]:
                x = np.array(
                    [
                        p["ratio"] - o["ratio"]
                        for p, o in zip(panel["points"], pts, strict=True)
                        if o[select] == tag
                    ]
                )
                stats = panel["summary"][tag]
                assert len(x) == stats["n"] and np.isclose(abs(x).mean(), stats["mae"])
                assert np.isclose(np.sqrt(np.mean(x * x)), stats["rmse"])
    print("M1000 direct and storage points checked for", len(a["responses"]), "cases")


def europoort():
    a = data("europoort")
    keys = ["mean_m", "amplitude_m", "lag_degrees"]
    phase = np.arange(720) * 2 * np.pi / 720

    def form(point):
        z, width, lag = (point[k]["center"] for k in keys)
        return z + width * np.cos(phase - np.deg2rad(lag))

    for row in a["stations"].values():
        stage = form(row["physical"]) - form(row["field"])
        assert np.isclose(
            np.sqrt(np.mean(stage**2)), row["errors"]["direct"]["rms_level_m"]
        )
    for name, stat in a["inland_mean"].items():
        rows = [
            row["errors"][name]
            for k, row in a["stations"].items()
            if k != "Hoek van Holland"
        ]
        assert len(rows) == 6
        assert np.isclose(
            stat["rms_level_m"], np.mean([r["rms_level_m"] for r in rows])
        )
        assert stat["lower_level_m"] <= stat["rms_level_m"] <= stat["upper_level_m"]
    print("Europoort harmonic reconstruction checked")


def replay():
    tests = data("screen")
    records = {k: {**data("control-" + k), **data("barriers-" + k)} for k in tests}
    totals = defaultdict(list)
    with np.load("station-terms.npz", allow_pickle=False) as z:
        rows = z["terms"]
        keys = z["key"]
        assert len(keys) == len(set(keys))
        for label, terms in zip(keys, rows, strict=True):
            key, name, site, panel = label.split("/")
            stored = records[key][name]["stations"][site][panel]
            count, total, absolute, squares = terms
            assert count == stored["n"]
            mean = total / count
            mse = squares / count
            values = [
                mean,
                absolute / count,
                np.sqrt(mse),
                np.sqrt(max(0.0, mse - mean**2)),
            ]
            assert np.allclose(
                values,
                [stored[x] for x in ("bias", "mae", "rmse", "centered")],
                atol=1.0e-11,
                rtol=1.0e-11,
            )
            totals[key, name, panel].append(np.sqrt(mse))
    for (key, name, panel), v in totals.items():
        assert len(v) == 3
        assert np.isclose(np.mean(v), records[key][name]["mean_rmse"][panel])
        if name != "exterior":
            expected = 100 * (1 - np.mean(v) / np.mean(totals[key, "current", panel]))
            assert np.isclose(expected, tests[key][name]["mean_improvement_pct"][panel])
    for key, by_method in records.items():
        for name, r in by_method.items():
            if name == "exterior":
                continue
            info = r["hydraulics"]
            assert info["max_abs_flow_shut_m3s"] < 0.01
            assert info["net_storage_fraction_prism"] < 0.001
            assert info["max_roompot_kirchhoff_error_m3s"] < 0.01
            assert info["starts"] == (1 if key.startswith("pia") else 0)
            assert info["exterior_left_held_hours"] == (
                79 if key.startswith("ordinary") else 0
            )
            assert r["minimum_coverage"] > 0.90
            for panel in ("paired", "both_00"):
                sites = r["stations"]
                base = by_method["current"]["stations"]
                worst = 100 * (
                    max(sites[s][panel]["rmse"] / base[s][panel]["rmse"] for s in sites)
                    - 1
                )
                assert np.isclose(
                    worst, tests[key][name]["worst_station_increase_pct"][panel]
                )
    assert len(data("model-traces")["sha256"]) == 78
    print(len(rows), "station panels and", len(totals), "equal-weight rollups checked")
    print("78 native graph runs, including 6 controls, and 6 direct entrance controls")


if __name__ == "__main__":
    check_files()
    field()
    tank()
    europoort()
    replay()
