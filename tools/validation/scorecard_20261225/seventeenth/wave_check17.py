"""Check ocean experiments on the same masks as the ninth storm review."""

import json
from datetime import datetime
from pathlib import Path

import baymouth
import gates
from gates import read

NINE = gates.HERE.parent / "ninth/evidence"


def assess():
    cases = json.loads(Path(__file__).with_name("experiments.json").read_bytes())[
        "sandy"
    ]

    def reader(key, *args):
        if key == "figure18":
            return read(key, NINE)
        if key.startswith("momentum_"):
            row = read(key.replace("momentum_", "ocean_", 1))
            return row
        return read(key, *args)

    result = baymouth.assess(cases, reader, widened=True)
    table = read("stations")["sites"]
    previous = gates.HERE.parent / "tenth/evidence"
    for key, summary in result.items():
        row = read("ocean_" + key)
        checks = row["checks"]
        summary.update(
            hook_rmse_m=checks["hook_rmse"],
            ports=row["ports"],
            closure=checks["closure"],
        )
        if "audit" in key:
            match = summary["independent"] = {}
            for name, v in checks["independent"].items():
                _, _, kind, y, t = table[name]
                assert kind == "storm tide" and v["distance_m"] <= 1500
                assert y == v["obs_m"] and t == v["obs_utc"]
                lag = (
                    datetime.fromisoformat(v["model_utc"]) - datetime.fromisoformat(t)
                ).total_seconds() / 60
                match[name] = [v["model_m"] - y, lag, v["distance_m"]]
        if "inverse" in key:
            assert checks["uncorrected"]["closure"] < 1e-9
        name, event, scale = key.split("_")
        control = name.split("-advect")[0] + "-advect"
        assert name.endswith("-direction")
        waves = checks["waves"]
        assert 0 < waves["maximumRatio"] <= (0.45 if "-early" in name else 0.6) + 1e-9
        assert len(waves["probes"]) == 4 and all(
            len(p) == len(row["storage_m3"]) + 239 and min(p) >= 0
            for p in waves["probes"]
        )
        summary["probe_peak_Hs_m"] = [max(x[240:]) for x in waves["probes"]]
        summary["buoy_gaps"] = waves["gaps"]
        control_key = f"ocean_{control}_{event}_{scale}"
        ref = read(control_key, previous)
        assert ref["ports"] == row["ports"] and ref["locations"] == row["locations"]
        summary["wave_change_m"] = [
            x["level"] - y["level"]
            for x, y in zip(row["propagation"][5:], ref["propagation"][5:], strict=True)
        ]
        assert len(summary["wave_change_m"]) == 4
        assert all(0 <= x <= 90 for x in waves["spreadDegrees"])
        summary["bulk_fallback"] = waves["fallback"]
    from math import isfinite

    from verdict import verify

    prior = gates.HERE.parent / "twelfth/evidence"
    for key, summary in result.items():
        _, event, scale = key.split("_")
        row = read("ocean_" + key)
        assert row == read("ocean_" + key, prior)
        short = event + "_" + scale
        sec = read("section_" + short)
        assert len(sec["z"]) == len(sec["coarse"]) == len(row["storage_m3"]) + 240
        assert all(len(a) == len(sec["x"]) and all(map(isfinite, a)) for a in sec["z"])
        assert all(
            abs(
                max(a[i] for a in sec["coarse"][240:])
                - row["propagation"][5 + i]["level"]
            )
            < 1e-9
            for i in range(4)
        )
        assert sec == read(
            "section_" + short, gates.HERE.parent / "thirteenth/evidence"
        )
        flux = read("incident_" + short)
        assert len(flux["flux"]) == len(sec["z"]) - 1
        assert all(
            abs(sum(w for _, w in weights) - 1) < 1e-10
            and all(0 <= j < len(flux["cells"]) and w >= 0 for j, w in weights)
            for g in flux["weights"].values()
            for weights in g.values()
        )
        assert all(
            arr is None or (len(arr) == len(flux["cells"]) and min(arr) >= 0)
            for f in flux["flux"]
            for arr in f
        )
        sites = summary["nested"] = {}
        kb = "01407081"
        reference = row["sites"][kb]
        summary["offshore_distance_m"] = row["locations"][0][3]
        pairs = read("paired_" + short)
        assert set(pairs) == ({"6", "8", "12"} if short == "sandy_5" else {"8", "12"})
        for k, pair in pairs.items():
            name = "island"
            p = read(name + "_" + short + "_" + k)
            d = p["checks"]
            before = read("shore_" + short + "_" + k)
            archive = gates.HERE.parent / "fourteenth/evidence"
            assert before == read("shore_" + short + "_" + k, archive)
            assert all(p["meta"][k] == v for k, v in before["meta"].items())
            baseline = read("paired_" + short, archive)[k]
            assert (
                baseline["gate"]["trace"]["observed"]
                == pair["gate"]["trace"]["observed"]
            )
            assert d["waves"]["maximumRatio"] <= 0.6 + 1e-9
            assert len(d["waves"]["probes"]) == 2
            assert all(
                len(u) == len(p["gate"]) + 239 and min(u) >= 0
                for u in d["waves"]["probes"]
            )
            assert (
                d["lost"] == d["limited"] == 0
                and 0 <= d["closure"] < 1e-9
                and 0 < d["peakCourant"] < 1
            )
            assert abs(sum(d["exchange"]) - d["storage"]) < 1
            meta = p["meta"]
            assert (
                meta["xy"][2] < 30 and meta["node_distance"] < 30 and meta["bed"] < -1
            )
            wet = min(p["gate"]) - meta["minimum"]
            assert wet > 0.02
            for kind, m in pair.items():
                assert m["plain"] == reference["plain"]
                w = m["wind"]
                assert (
                    w["n"] == reference["wind"]["n"]
                    and w["observed"] == reference["wind"]["observed"]
                )
                assert m["trace"]["observed"] == pair["gate"]["trace"]["observed"]
                assert len(p[kind]) == len(m["trace"]["model"]) == m["possible"]
                assert (
                    max(
                        abs(a - b)
                        for a, b in zip(p[kind], m["trace"]["model"], strict=True)
                    )
                    < 1e-9
                )
                verify(m["trace"], w)
                if event == "sandy":
                    assert m["trace"]["observed"] == reference["trace"]["observed"]
                    assert w["n"] == 201 and m["possible"] == 421 and not m["passes"]
                    assert (
                        abs(max(p[kind]) - 4.20624 - m["peak_only"]["difference_m"])
                        < 1e-9
                    )
                    assert m["peak_only"]["lag_minutes"] == 6 * (
                        p[kind].index(max(p[kind])) - 189
                    )
                else:
                    rise, lag, fall = w["lag_min"]
                    assert m["passes"] == (
                        abs(w["delta_m"]) <= 0.10
                        and abs(lag) <= 15
                        and max(abs(rise), abs(fall)) <= 30
                        and w["rmse"] < m["plain"]["rmse"]
                    )
            m = pair["gate"]
            w = m["wind"]
            out = sites[k] = {
                "previous_m": max(before["gate"]),
                "previous_rmse": baseline["gate"]["wind"]["rmse"],
                "increment_m": max(p["gate"]) - max(before["gate"]),
                "coincident_m": p["gate"][before["gate"].index(max(before["gate"]))]
                - max(before["gate"]),
                "max_Hs_m": max(d["waves"]["probes"][0][240:]),
                "dx": meta["dx"],
                "dy": meta["dy"],
                "distance_m": meta["xy"][2],
                "wet_m": wet,
                "closure": d["closure"],
                "courant": d["peakCourant"],
                "n": w["n"],
                "possible": m["possible"],
                "rmse": w["rmse"],
                "old_rmse": pair["old"]["wind"]["rmse"],
                "peak_m": max(p["gate"]),
                "old_m": max(p["old"]),
                "passed": m["passes"]
                and w["n"] == m["possible"]
                and w["rmse"] < baseline["gate"]["wind"]["rmse"],
            }
            if event == "sandy":
                out.update(
                    delta_m=m["peak_only"]["difference_m"],
                    lag=m["peak_only"]["lag_minutes"],
                    order_m=max(p["gate"])
                    - read("island_ocean_" + key)["propagation"][6]["level"],
                )
                out["passed"] &= out["order_m"] > 0
                assert not out["passed"]
            else:
                out.update(delta_m=w["delta_m"], lag=w["lag_min"])

        for mode in (
            ["island", "tile", "west", "narrows"] if short == "sandy_8" else ["island"]
        ):
            ocean = read(mode + "_ocean_" + key)
            c = ocean["checks"]
            assert all(row[k] == ocean[k] for k in ("ports", "locations", "dx", "dy"))
            for diagnostics in (c, c["uncorrected"]):
                assert diagnostics["lost"] == diagnostics["limited"] == 0
                assert (
                    0 <= diagnostics["closure"] < 1e-9
                    and 0 < diagnostics["peakCourant"] < 1
                )
            section = read(mode + "_section_" + short)
            inc = read(mode + "_incident_" + short)
            edge = read("edge_" + mode + "_" + short)
            assert all(inc[k] == flux[k] for k in ("weights", "cells"))
            assert len(inc["flux"]) == len(flux["flux"])
            assert all(
                arr is None or (len(arr) == len(inc["cells"]) and min(arr) >= 0)
                for f in inc["flux"]
                for arr in f
            )
            assert len(section["z"]) == len(sec["z"])
            assert all(
                len(a) == len(sec["x"]) and all(map(isfinite, a)) for a in section["z"]
            )
            assert all(
                abs(
                    max(a[i] for a in section["coarse"][240:])
                    - ocean["propagation"][5 + i]["level"]
                )
                < 1e-9
                for i in range(4)
            )
            metrics = summary.setdefault("island", {})[mode] = {
                "hook_rmse_m": c["hook_rmse"],
                "closure": c["closure"],
                "courant": c["peakCourant"],
                "path": edge["path"],
                "propagation": ocean["propagation"],
                "sites": {},
            }
            for name, site in ocean["sites"].items():
                base = row["sites"][name]
                assert site["plain"] == base["plain"]
                assert all(
                    site["wind"][k] == base["wind"][k] for k in ("n", "observed")
                )
                if event == "sandy":
                    assert site["trace"]["observed"] == base["trace"]["observed"]
                    excluded = read("weather", gates.HERE / "evidence")["excluded"][
                        name
                    ]
                    verify(
                        dict(
                            site["trace"],
                            observed=[
                                None if i in excluded else v
                                for i, v in enumerate(site["trace"]["observed"])
                            ],
                        ),
                        site["wind"],
                    )
                metrics["sites"][name] = [base["wind"]["rmse"], site["wind"]["rmse"]]
            if event == "sandy":
                metrics["high_water"] = {}
                for name, v in c["independent"].items():
                    _, _, kind, y, t = table[name]
                    assert (
                        v["obs_m"] == y
                        and v["obs_utc"] == t
                        and v["cell"] == row["checks"]["independent"][name]["cell"]
                    )
                    lag = (
                        datetime.fromisoformat(v["model_utc"])
                        - datetime.fromisoformat(t)
                    ).total_seconds() / 60
                    metrics["high_water"][name] = [
                        v["model_m"] - y,
                        lag,
                        v["distance_m"],
                    ]
                from bergen17 import check

                metrics["bergen"] = check(scale, mode)
                if mode == "island":
                    summary["continuous"] = sustained(scale, row, ocean)
        for trial, case in read("details_" + short).items():
            mode, size = trial.split("_")
            rec = read(mode + "_" + short + "_" + size)
            ref = read("shore_" + short + "_" + size)
            d = rec["checks"]
            assert (
                d["limited"] == d["lost"] == 0
                and d["peakCourant"] < 1
                and d["closure"] < 1e-9
            )
            assert abs(sum(d["exchange"]) - d["storage"]) < 1
            assert d["waves"]["maximumRatio"] <= 0.6 + 1e-9
            assert min(rec["gate"]) - rec["meta"]["minimum"] > 0.02
            assert rec["meta"] == ref["meta"] and len(rec["gate"]) == len(ref["gate"])
            for name, detail in case.items():
                verify(detail["trace"], detail["wind"])
                assert (
                    detail["trace"]["observed"]
                    == pairs[size]["gate"]["trace"]["observed"]
                )
                assert (
                    max(
                        abs(x - y)
                        for x, y in zip(
                            detail["trace"]["model"], rec[name], strict=True
                        )
                    )
                    < 1e-9
                )

            info = sites[size].setdefault("scenarios", {})
            info[mode] = {
                "peak": max(rec["gate"]),
                "delta": max(rec["gate"]) - max(ref["gate"]),
                "closure": d["closure"],
                "courant": d["peakCourant"],
                "rmse": case["gate"]["wind"]["rmse"],
            }
    return result


def sustained(scale, control, island):
    """Paired error on windows above the sensor floor, separate from published raw maxima."""
    rec = read("records")
    a, b = [read("routes_" + m + "_sandy_" + scale) for m in ("control", "island")]
    prior = read("gauges_control_" + scale)
    for r in (a, b):
        r["series"] = {k: v for k, v in r["series"].items() if k.startswith("SSS-")}
    assert prior["first"] == "2012-10-29T06:00:00Z" and prior["step"] == 360
    assert a["series"] == prior["series"]
    assert (
        set(a["series"])
        == set(b["series"])
        == {
            k
            for k, v in rec.items()
            if "levels" in v and (scale == "5" or k != "SSS-NY-KIN-003WL")
        }
    )
    out = {}
    for site, x in a["series"].items():
        y = rec[site]["levels"]
        z = b["series"][site]
        keep = [i for i, v in enumerate(y) if v is not None]
        assert len(x) == len(y) == len(z) == 421
        assert all(y[i] >= rec[site]["limit_ft"] * 0.3048 for i in keep)
        assert abs(rec[site]["published_minus_series_m"]) <= 0.003049
        peak = max(keep, key=y.__getitem__)
        # Compare full modeled peaks to the largest supported measurement.
        # Do not treat a fragment as a complete record of propagation.
        for model, series in ((control, x), (island, z)):
            assert (
                abs(max(series) - model["checks"]["independent"][site]["model_m"])
                < 1e-9
            )
        out[site] = {
            "n": len(keep),
            "indices": [peak, x.index(max(x)), z.index(max(z))],
            "peaks_m": [y[peak], max(x), max(z)],
            "bracketed": all(i in keep for i in range(peak - 5, peak + 6)),
            "rmse_m": [
                (sum((m[i] - y[i]) ** 2 for i in keep) / len(keep)) ** 0.5
                for m in (x, z)
            ],
            "lag_min": [6 * (m.index(max(m)) - peak) for m in (x, z)],
        }
    return out
