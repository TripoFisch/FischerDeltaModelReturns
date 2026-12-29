"""Transfer a two-day consistency check to Morgan City's historical heat test.

The only intervention is in the amplitude of the pre-issue anomaly. The
seasonal baseline, target clocks and 14-day thermal decay remain fixed.
"""

import json
import sys
from hashlib import sha256
from math import exp, isfinite
from pathlib import Path
from statistics import fmean

SOURCE = Path(__file__).resolve().parent.parent / "morgan_heat_20261227"
OUT = Path(__file__).with_name("morgan-transfer.json")
METHODS = ("held", "season", "fixed", "consistent")
BANDS = {"full": (1, 14), "week1": (1, 7), "week2": (8, 14)}


def common_sign(older, recent):
    """Return the signed portion shared by both finite departures."""
    if not (isfinite(older) and isfinite(recent)):
        raise ValueError("both residuals must be finite")
    if older > 0 and recent > 0:
        return min(older, recent)
    if older < 0 and recent < 0:
        return max(older, recent)
    return 0.0


def initial(clock, delay, series, normal, source):
    """Use original hourly support and revision cutoffs. No target data here."""
    issue = clock["issue"]
    hour = source.H
    stop = issue - delay * hour
    residuals = {}
    for t in range(stop - 71 * hour, stop + hour, hour):
        if t in series and series[t][1] <= issue:
            residuals[t] = series[t][0] - normal[source.day_key(t)]
    assert len(residuals) == clock["count"] and max(residuals) == clock["last"]
    assert abs(fmean(residuals.values()) - clock["anomaly"]) < 1e-9
    blocks = []
    for offset in (24, 0):
        end = stop - offset * hour
        values = [v for t, v in residuals.items() if end - source.DAY < t <= end]
        blocks.append(
            {"end": end, "n": len(values), "mean": fmean(values) if values else None}
        )
    short = any(x["n"] < 20 for x in blocks)
    # Keep every original comparison, even when a second day's support is weak.
    anomaly = (
        clock["anomaly"] if short else common_sign(blocks[0]["mean"], blocks[1]["mean"])
    )
    return {**clock, "windows": blocks, "fallback": short, "consistent": anomaly}


def score(rows, source):
    result = source.summarize(rows, METHODS)
    for key in METHODS:
        result[key]["mae"] = fmean(
            abs(r["predictions"][key] - r["observed"]) for r in rows
        )
    return result


def evaluate(data, delay, series, normal, source):
    clocks = {
        c["issue"]: initial(c, delay, series, normal, source) for c in data["clocks"]
    }
    assert len(clocks) == 25
    rows = []
    for row in data["rows"]:
        clock = clocks[row["issue"]]
        age = (row["target"] + source.DAY // 2 - clock["last"]) / source.DAY
        predictions = {key: row["predictions"][key] for key in METHODS[:-1]}
        assert age > 0 and predictions["held"] == clock["held"]
        assert predictions["fixed"] == predictions["season"] + clock["anomaly"] * exp(
            -age / 14
        )
        predictions["consistent"] = predictions["season"] + clock["consistent"] * exp(
            -age / 14
        )
        rows.append({**row, "predictions": predictions})
    assert len(rows) == 350
    by_band = {}
    for name, (lo, hi) in BANDS.items():
        sample = [r for r in rows if lo <= r["lead"] <= hi]
        summary = score(sample, source)
        assert summary["starts"] == 25 and summary["n"] == 25 * (hi - lo + 1)
        comparisons = {}
        for issue in clocks:
            group = [r for r in sample if r["issue"] == issue]
            assert sorted(r["lead"] for r in group) == list(range(lo, hi + 1))
            values = score(group, source)
            comparisons[str(issue)] = {k: values[k]["rmse"] for k in METHODS}
        summary["rmse_by_issue"] = comparisons
        summary["against"] = {}
        for key in METHODS[:-1]:
            shifts = {d: v["consistent"] - v[key] for d, v in comparisons.items()}
            summary["against"][key] = {
                "improved": sum(z < -1e-10 for z in shifts.values()),
                "losses": [int(d) for d, z in shifts.items() if z > 1e-10],
                "worse_over_5pct": [
                    int(d)
                    for d, v in comparisons.items()
                    if v["consistent"] > 1.05 * v[key] + 1e-10
                ],
                "rmse_change": summary["consistent"]["rmse"] - summary[key]["rmse"],
            }
        by_band[name] = summary
    return {
        "clocks": list(clocks.values()),
        "fallbacks": sum(c["fallback"] for c in clocks.values()),
        "zeroed": sum(
            not c["fallback"] and c["consistent"] == 0 for c in clocks.values()
        ),
        "bands": by_band,
        "rows": rows,
    }


def main():
    sys.path.insert(0, str(SOURCE))
    import morgan_memory as source

    archive = source.read(SOURCE / "temperatures.json")
    reference = source.read(SOURCE / "memory.json")
    trial = source.run(archive)
    assert source.rounded(trial["normals"]) == reference["normals"]
    assert set(trial["delays"]) == {"2", "6"}
    normal = {int(k): v for k, v in trial["normals"].items()}
    series = {t: (v, modified) for t, v, modified in archive["observations"]}
    result = {
        "station": "USGS 07381600",
        "quantity": "daily water temperature in degrees Celsius",
        "kind": "Morgan City historical experiment with overlapping dates",
        "sha256": {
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
    for k, data in trial["delays"].items():
        expected = reference["delays"][k]
        for name in ("clocks", "rows"):
            assert source.rounded(data[name]) == expected[name]
        assert source.rounded(source.score(data["rows"])) == expected["scores"]
        run = evaluate(data, int(k), series, normal, source)
        result["delays"][k] = run
        print("delay h", k, "fallbacks", run["fallbacks"], "zeroed", run["zeroed"])
        for name, b in run["bands"].items():
            metrics = " ".join(f"{m}={b[m]['rmse']:.4f}" for m in METHODS)
            print(
                name,
                "RMSE",
                metrics,
                "losses vs fixed",
                len(b["against"]["fixed"]["losses"]),
            )
    OUT.write_text(
        json.dumps(result, allow_nan=False, indent=1) + "\n", encoding="utf-8"
    )


if __name__ == "__main__":
    main()
