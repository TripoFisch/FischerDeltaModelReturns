"""Historical Morgan City temperature test with pre-issue thermal persistence.

The local decay estimate reflects all changes seen at the thermometer.
It is not a measurement of the hydraulic residence time.
"""

import itertools
import json
import sys
from hashlib import sha256
from math import exp, fsum, isfinite, log
from pathlib import Path
from statistics import fmean

SOURCE = Path(__file__).resolve().parent.parent / "morgan_heat_20261227"
BANDS = {"full": (1, 14), "week1": (1, 7), "week2": (8, 14)}
CONTROLS = ("held", "season", "fixed")


def persistence(blocks):
    """Fit adjacent daily departures through zero, without bridging missing days."""
    runs = longest = 0
    pairs = []
    for a, b in itertools.pairwise(blocks):
        if a is None or b is None:
            runs = 0
            continue
        if not (isfinite(a) and isfinite(b)):
            raise ValueError("unexpected nonfinite anomaly")
        pairs.append((a, b))
        runs += 1
        longest = max(longest, runs)
    energy = fsum(x * x for x, _ in pairs)
    info = {"pairs": len(pairs), "consecutive_pairs": longest, "energy": energy}
    if longest < 20 or energy <= 0:
        reason = "insufficient consecutive pairs" if longest < 20 else "zero energy"
        return {**info, "fallback": reason, "tau_days": 14.0}
    raw = fsum(x * y for x, y in pairs) / energy
    rho = min(exp(-1 / 30), max(exp(-1), raw))
    return {
        **info,
        "fallback": None,
        "rho_raw": raw,
        "rho": rho,
        "bounded": rho != raw,
        "tau_days": -1 / log(rho),
    }


def response(clock, stop, residuals, source):
    windows = []
    for i in range(59, -1, -1):
        end = stop - source.DAY * i
        group = [
            residuals[t]
            for t in range(end - 23 * source.H, end + 1, source.H)
            if t in residuals
        ]
        windows.append(
            {
                "end": end,
                "hours": len(group),
                "mean": fmean(group) if len(group) >= 20 else None,
            }
        )
    return {
        "amplitude": clock["anomaly"],
        "blocks": windows,
        **persistence([w["mean"] for w in windows]),
    }


def cutoff(clock, delay, observations, normal, source, hours):
    """Return only the available versions of the requested past observations."""
    stop = clock["issue"] - delay * source.H
    residuals = {}
    for t in range(stop - (hours - 1) * source.H, stop + source.H, source.H):
        if t in observations and observations[t][1] <= clock["issue"]:
            residuals[t] = observations[t][0] - normal[source.day_key(t)]
    h = [y for t, y in residuals.items() if t > stop - 72 * source.H]
    assert len(h) == clock["count"] >= 58
    assert stop - 2 * source.H <= max(residuals) == clock["last"] <= stop
    assert abs(fmean(h) - clock["anomaly"]) < 1e-9
    return stop, residuals


def compare(rows, source, method):
    """Keep warm/cold ecological threshold errors and paired start-level losses."""
    methods = (*CONTROLS, method)
    scores = source.score(rows, methods)
    bands = {}
    for name, (lo, hi) in BANDS.items():
        sample = [r for r in rows if lo <= r["lead"] <= hi]
        summary = source.summarize(sample, methods)
        assert summary["starts"] == 25 and summary["n"] == 25 * (hi - lo + 1)
        for key in methods:
            summary[key]["mae"] = fmean(
                abs(r["predictions"][key] - r["observed"]) for r in sample
            )
        comparisons = {}
        for issue in sorted({r["issue"] for r in rows}):
            group = [r for r in sample if r["issue"] == issue]
            assert sorted(r["lead"] for r in group) == list(range(lo, hi + 1))
            values = source.summarize(group, methods)
            comparisons[str(issue)] = {k: values[k]["rmse"] for k in methods}
        summary["rmse_by_issue"] = comparisons
        summary["against"] = {}
        for key in CONTROLS:
            shifts = {d: v[method] - v[key] for d, v in comparisons.items()}
            summary["against"][key] = {
                "improved": sum(z < -1e-10 for z in shifts.values()),
                "losses": [int(d) for d, z in shifts.items() if z > 1e-10],
                "worse_over_5pct": [
                    int(d)
                    for d, v in comparisons.items()
                    if v[method] > 1.05 * v[key] + 1e-10
                ],
                "rmse_change": summary[method]["rmse"] - summary[key]["rmse"],
                "category_change": summary[method]["wrong"] - summary[key]["wrong"],
            }
        bands[name] = summary
    flags = []
    for name, band in bands.items():
        if band[method]["rmse"] > band["fixed"]["rmse"] + 1e-10:
            flags.append(f"{name} RMSE exceeds fixed")
        if band[method]["wrong"] > band["fixed"]["wrong"]:
            flags.append(f"{name} category count exceeds fixed")
    return {
        "bands": bands,
        "detailed": scores,
        "vs_fixed_failures": flags,
        "original_hold_and_season_gate": source.decision(scores, method),
    }


def replay(method, initialize, hours, dest):
    """Give an initializer only its own past data, then verify all future daily estimates."""
    sys.path.insert(0, str(SOURCE))
    import morgan_memory as source

    archive = source.read(SOURCE / "temperatures.json")
    reference = source.read(SOURCE / "memory.json")
    original = source.run(archive)
    assert source.rounded(original["normals"]) == reference["normals"]
    assert set(original["delays"]) == {"2", "6"}
    normal = {int(k): v for k, v in original["normals"].items()}
    obs = {t: (v, changed) for t, v, changed in archive["observations"]}
    result = {
        "station": "USGS 07381600",
        "quantity": "daily water temperature in degrees Celsius",
        "method": method,
        "history_hours": hours,
        "input_sha256": {
            f: sha256((SOURCE / f).read_bytes()).hexdigest()
            for f in (
                "temperatures.json",
                "memory.json",
                "support.json",
                "morgan_memory.py",
                "morgan_water.py",
            )
        },
        "delays": {},
    }
    for k, data in original["delays"].items():
        expected = reference["delays"][k]
        for name in ("clocks", "rows"):
            assert source.rounded(data[name]) == expected[name]
        assert source.rounded(source.score(data["rows"])) == expected["scores"]
        starts = {}
        for c in data["clocks"]:
            stop, history = cutoff(c, int(k), obs, normal, source, hours)
            starts[c["issue"]] = {
                **c,
                "cutoff": stop,
                **initialize(c, stop, history, source),
            }
        assert len(starts) == 25
        rows = []
        for row in data["rows"]:
            c = starts[row["issue"]]
            age = (row["target"] + source.DAY // 2 - c["last"]) / source.DAY
            p = {key: row["predictions"][key] for key in CONTROLS}
            assert age > 0 and p["held"] == c["held"]
            assert p["fixed"] == p["season"] + c["anomaly"] * exp(-age / 14)
            p[method] = p["season"] + c["amplitude"] * exp(-age / c["tau_days"])
            if c["fallback"]:
                assert p[method] == p["fixed"]
            rows.append({**row, "predictions": p})
        assert len(rows) == 350
        run = compare(rows, source, method)
        run["clocks"] = list(starts.values())
        run["fallbacks"] = sum(bool(c["fallback"]) for c in starts.values())
        run["rows"] = rows
        result["delays"][k] = run
        print(
            method,
            "delay h",
            k,
            "fallbacks",
            run["fallbacks"],
            "flags",
            run["vs_fixed_failures"],
        )
        for name, b in run["bands"].items():
            metrics = " ".join(f"{m}={b[m]['rmse']:.4f}" for m in (*CONTROLS, method))
            print(
                name,
                "RMSE",
                metrics,
                "losses vs fixed",
                len(b["against"]["fixed"]["losses"]),
            )
    dest.write_text(
        json.dumps(result, allow_nan=False, indent=1) + "\n", encoding="utf-8"
    )


if __name__ == "__main__":
    replay(
        "response", response, 60 * 24, Path(__file__).with_name("morgan-response.json")
    )
