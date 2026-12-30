"""Score the positive-pole and finite-wall reports against unchanged measurements."""

import json
import sys
from pathlib import Path

import grade
import numpy as np
import replay

KEYS = ("mae", "rmse")
FREQ = (0.1, 1.0, 10.0, 50.0)


def contrasts(model, primary, other):
    peak = {}
    for date in replay.DATES:
        with (
            np.load(model / f"{date}-{primary}.npz") as a,
            np.load(model / f"{date}-{other}.npz") as b,
        ):
            np.testing.assert_array_equal(a["times"], b["times"])
            np.testing.assert_array_equal(a["sites"], b["sites"])
            delta = np.abs(a["ssc"].astype(float) - b["ssc"])
            peak[date] = dict(
                zip(a["sites"].tolist(), delta.max(axis=0).tolist(), strict=True)
            )
    return peak


def comparison(model, summary, primary, other):
    scores = [summary[m]["grouped"]["all"] for m in (primary, other)]
    peak = contrasts(model, primary, other)
    relative = {k: abs(scores[0][k] / scores[1][k] - 1) for k in KEYS}
    hi = max(s for records in peak.values() for s in records.values())
    return {
        "primary": primary,
        "comparison": other,
        "station_delta": peak,
        "largest_delta": hi,
        "relative": relative,
        "passed": bool(hi <= 0.05 and max(relative.values()) <= 0.001),
    }


def extras(model, series):
    record = {}
    for d in replay.DATES:
        row = {}
        for name in series:
            row.update(json.loads((model / f"{d}-{name}.json").read_bytes()))
        for details in row.values():
            for key in ("eroded_kg", "holland_kg"):
                total = sum(x[key] for x in details.values())
                for v in details.values():
                    v[key + "_percent"] = 100.0 * v[key] / total
        record[d] = row
    return record


def setup(label):
    if label == "residue":
        import oscillatory as osc
        import residue as r

        modes = ("both", *osc.MODES, *r.MODES)
        convergence = [("fixed8", "fixed16"), ("viscous8", "viscous16")]
        analysis = [
            ("fixed8", "slab8"),
            ("fixed16", "slab16"),
            ("viscous8", "eddy8"),
            ("viscous16", "eddy16"),
        ]
        response = {}
        for y in FREQ:
            q = np.sqrt(y * 1j)
            exact = 1j * y * np.tanh(q) / (q - np.tanh(q))
            row = response[str(y)] = {}
            for n in (4, 8, 16):
                row["original" + str(n)] = abs(osc.harmonic(y * 1j, n) / exact - 1)
                for prefix in ("fixed", "viscous"):
                    row[prefix + str(n)] = abs(r.harmonic(y * 1j, n) / exact - 1)
        return modes, r.MODES, convergence, analysis, response
    if label != "wall":
        raise ValueError(label)
    import response as w

    modes = ("both", "phaseref", "fixed16", "viscous16", *w.MODES)
    convergence = [(f"wall_{k}_4", f"wall_{k}_8") for k in w.KINDS]
    analysis = [("wall_log_8", "fixed16"), ("wall_eddy_8", "viscous16")]
    response = {
        str(y): {
            f"wall_{k}_{n}": abs(
                w.transfer(w.VISC[k], n, y * 1j) / w.exact(w.VISC[k], y * 1j) - 1
            )
            for k in w.KINDS
            for n in (4, 8)
        }
        for y in FREQ
    }
    return modes, w.MODES, convergence, analysis, response


def run(model, archive, label):
    modes, candidates, numerical, analysis, errors = setup(label)
    result = grade.score(model, archive, modes)
    record = extras(
        model,
        ("phase", "residue") if label == "residue" else ("phase", "residue", "wall"),
    )
    summary = result["summary"]
    comparisons = [comparison(model, summary, *pair) for pair in numerical]
    result["resolution"] = comparisons
    result["between_laws"] = [comparison(model, summary, *pair) for pair in analysis]
    result["frequency_relative_error"] = errors
    for d, details in record.items():
        records = result["periods"][d]["ledger"]
        if records["both"]["channel_hash"] != records["phaseref"]["channel_hash"]:
            raise ValueError("Reference no longer identical")
        for k in candidates:
            np.testing.assert_allclose(
                sum(v["holland_kg"] for v in details[k].values()),
                records[k]["local"]["erosion_kg"],
                rtol=1e-10,
            )
    result["timing"] = {
        d: {k: v for k, v in row.items() if k in modes} for d, row in record.items()
    }
    for k in candidates:
        score = summary[k]
        if score["quarter_hours"] != 17745 or score["matched"]["periods"] != 13:
            raise ValueError("Unexpected support")
        guards = score["guards"]
        guards["station_periods"] = not score["regressions"]
        guards["frequency"] = bool(
            all(row.get(k, 0.0) <= 0.0004 for row in errors.values())
        )
        guards["resolution"] = all(
            c["passed"] for c in comparisons if k in (c["primary"], c["comparison"])
        )
        score["passes"] = all(guards.values())
    return result


if __name__ == "__main__":
    data = run(Path(sys.argv[1]), Path(sys.argv[2]), sys.argv[3])
    Path(sys.argv[4]).write_text(json.dumps(data, indent=2, allow_nan=False) + "\n")
    print(data["frequency_relative_error"]["50.0"])
    print([(v["primary"], v["largest_delta"], v["passed"]) for v in data["resolution"]])
    for k, row in data["summary"].items():
        if "grouped" not in row:
            continue
        sites = row["grouped"]["all"]
        print(
            k,
            *[round(sites[x], 5) for x in KEYS],
            *[round(v["rmse"], 4) for v in sites["by_site"].values()],
            ",".join(p for p, ok in row["guards"].items() if not ok),
        )
