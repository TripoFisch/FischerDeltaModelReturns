"""Keep first-passage, tracer and numerical errors visibly separate."""

import numpy as np

from fc_fetch import read, save
from fc_lock import selected


def aggregate(r):
    return {
        name: float(np.mean([abs(x[name]) for x in r]))
        for name in ("centroid", "sd", "spread_log")
    }


def native_summary(table):
    out = {}
    for kind in ("parabola", "river", "storage"):
        records = []
        total = late = missing = 0
        for k, choices in table.items():
            for sample in choices[kind]["groups"]:
                var = sample["var"]
                spread = np.sqrt(sample["variance"])
                z = np.sqrt(var)
                records.append(
                    {
                        "key": int(k),
                        "centroid": sample["mean"] - sample["t"],
                        "sd": spread - z,
                        "spread_log": np.log(spread / z),
                        "later": sample["late_6T"],
                        "rescaled": spread - z / np.sqrt(10.0)
                        if k == "3300"
                        else spread - z,
                    }
                )
                total += sample["n"]
                late += sample["late"]
                missing += sample["missing"]
        out[kind] = {"total": total, "late": late, "missing": missing}
        for label, rows in (
            ("all", records),
            ("excluding_3300", [r for r in records if r["key"] != 3300]),
            (
                "rough_slopes",
                [r for r in records if r["key"] >= 2800 and r["key"] != 3300],
            ),
            ("early", [r for r in records if r["key"] != 3300 and not r["later"]]),
            ("late_6T", [r for r in records if r["key"] != 3300 and r["later"]]),
        ):
            out[kind][label] = {"n": len(rows), **aggregate(rows)}
        out[kind]["sd_rescaled"] = np.mean([abs(r["rescaled"]) for r in records])
    return out


def safety(table):
    rows = [g for records in table.values() for g in records.values()]
    errors = {}
    for method in (
        "trace_open_concentration",
        "trace_open_passage",
        "match_open_concentration",
        "trace_fine_open_concentration",
        "trace_long_open_concentration",
        "native_open_passage",
    ):
        cases = [r["diagnostics"][method] for r in rows]
        errors[method] = {
            k: max(abs(s[k]) for s in cases)
            for k in ("negative_weight", "tail_last_tenth", "mean_offset", "sd_offset")
        }
        if method.endswith("passage"):
            errors[method]["mass_error"] = max(abs(s["mass"] - 1) for s in cases)
    difference = {}
    for a, b in (("trace", "trace_long"), ("trace", "trace_fine")):
        pair = [
            (
                r["scores"][a + "_open_concentration"],
                r["scores"][b + "_open_concentration"],
            )
            for r in rows
        ]
        difference[b] = {
            k: max(abs(x[k] - y[k]) for x, y in pair)
            for k in ("W1", "centroid", "sd", "late", "peak")
        }
    return errors, difference


def compare(scores):
    return {
        k: {
            "beats_parcels": all(
                v[j] < scores[ref][j]
                for ref in ("river", "parabola")
                for j in ("W1", "peak", "late")
            ),
            "W1_better_than_parabola": sum(
                1
                for key, p in v["series"].items()
                if p["W1"] < scores["parabola"]["series"][key]["W1"]
            ),
        }
        for k, v in scores.items()
    }


if __name__ == "__main__":
    selected()
    errors, diffs = safety(read("passages"))
    save(
        "audit",
        {
            "native": native_summary(read("arrivals")),
            "inversion": errors,
            "refinement": diffs,
            "tests": compare(read("distributions")),
        },
    )
