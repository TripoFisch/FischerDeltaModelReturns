"""Separate time-of-sampling and vertical contrasts on the same field visits."""

import json
import sys
from collections import Counter
from pathlib import Path

import field
import numpy as np
import replay
import score

LEVELS = ("upper", "lower")
SENSITIVITY = (0.0, 0.5, 1.0, 1.5)


def split(values):
    """Rows at upper and lower bottle time respectively. Columns upper, lower."""
    data = np.asarray(values, dtype=float)
    if data.shape != (2, 2) or not np.isfinite(data).all() or data.min() <= 0:
        raise ValueError("Both strict optical measurements required at both times")
    y = np.log(data)
    vertical = y[:, 1] - y[:, 0]
    measured = y[1, 1] - y[0, 0]
    change = y[1].mean() - y[0].mean()
    if abs(vertical.mean() + change - measured) > 1e-12:
        raise ValueError("Identity failure")
    return measured, vertical[0], vertical[1], change


def summary(logratio):
    if not len(logratio):
        return {"n": 0}
    x = np.asarray(logratio)
    return {
        "n": len(x),
        "median_ratio": np.median(np.exp(x)),
        "higher": int((x > 0).sum()),
        "higher_even_reduced": int((x > np.log(1.1 / 0.9)).sum()),
        "higher_when_enhanced": int((x > np.log(0.9 / 1.1)).sum()),
    }


def visits(path, site):
    reference = {
        r["file"]: r["sha256"] for r in field.read_json(field.ROOT / "sources.json")
    }
    names = {f"ts-{site}.json"} | {
        f
        for f in reference
        if f.startswith("inst-" + site + "-") and f.endswith(".csv")
    }
    if {f.name for f in path.glob(f"inst-{site}-*.csv")} | {f"ts-{site}.json"} != names:
        raise ValueError("Optical file set changed")
    for name in sorted(names):
        if replay.digest(path / name) != reference[name]:
            raise ValueError("Optical archive changed")
    optical, flags, _ = field.optical_usgs(path, site)
    rows = []
    for up, lo in score.pairs(score.read_samples()[site]):
        delay = (lo["time"] - up["time"]).total_seconds()
        if abs(delay) > 900:
            continue
        matrix = [[optical.get((r["time"], h), []) for h in LEVELS] for r in (up, lo)]
        eligible = all(len(v) == 1 for readings in matrix for v in readings)
        if up["warm"] != lo["warm"]:
            raise ValueError("Inconsistent sample date")
        rows.append(
            {
                "difference": lo["ssc"] - up["ssc"],
                "logratio": np.log(lo["ssc"] / up["ssc"]),
                "order": "upper_first"
                if delay > 0
                else "lower_first"
                if delay < 0
                else "together",
                "season": "warm" if up["warm"] else "cool",
                "present": sum(len(v) == 1 for readings in matrix for v in readings),
                "matrix": split(np.array(matrix).reshape(2, 2)) if eligible else None,
            }
        )
    return rows, dict(flags), sorted(names)


def describe(rows):
    if not rows:
        return {"visits": 0}
    supported = [r for r in rows if r["matrix"] is not None]
    out = {
        "visits": len(rows),
        "observed": summary([r["logratio"] for r in rows]),
        "median_contrast_mg_L": np.median([r["difference"] for r in rows]),
        "available_readings": dict(Counter(r["present"] for r in rows)),
        "supported": len(supported),
    }
    if not supported:
        return out
    f, first, last, time = np.array([r["matrix"] for r in supported]).T
    vertical = (first + last) / 2
    lab = np.array([r["logratio"] for r in supported])
    out["median_supported_contrast_mg_L"] = np.median(
        [r["difference"] for r in supported]
    )
    out["optical"] = {
        "at_sample_times": summary(f),
        "at_upper_collection": summary(first),
        "at_lower_collection": summary(last),
        "geometric_simultaneous": summary(vertical),
        "median_log_change": np.median(time),
        "fraction_absolute_time": abs(time).sum()
        / max(1e-12, (abs(vertical) + abs(time)).sum()),
        "timing_changes_sign": int(sum(np.sign(vertical) != np.sign(f))),
        "change_vs_upper_time": int(sum(np.sign(first) != np.sign(f))),
        "change_vs_lower_time": int(sum(np.sign(last) != np.sign(f))),
        "lab_sign_matches_simultaneous": int(sum(np.sign(vertical) == np.sign(lab))),
    }
    out["hypothetical_lab"] = {
        str(k): summary(lab - k * time)
        | {"sign_changes": int(sum(np.sign(lab) != np.sign(lab - k * time)))}
        for k in SENSITIVITY
    }
    return out


def analyze(path, site):
    rows, excluded, names = visits(path, site)
    tests = {"all": describe(rows)}
    for key, labels in (
        ("season", ("warm", "cool")),
        ("order", ("upper_first", "lower_first", "together")),
    ):
        for label in labels:
            tests[label] = describe([r for r in rows if r[key] == label])
    enough = tests["all"]["supported"] >= 10 and all(
        tests[s].get("supported", 0) >= 5 for s in ("warm", "cool")
    )
    signs = all(
        t.get("supported", 0)
        and t["observed"]["median_ratio"] > 1
        and all(x["median_ratio"] > 1 for x in t["hypothetical_lab"].values())
        for t in (tests[k] for k in ("all", "warm", "cool"))
    )
    robust = bool(
        tests["all"]["supported"]
        and all(
            x["higher_even_reduced"] >= 0.7 * x["n"]
            for x in tests["all"]["hypothetical_lab"].values()
        )
    )
    return {
        "source_receipts": names,
        "excluded_optical_readings": excluded,
        "checks": tests,
        "guards": {"count": enough, "signs": signs, "uncertainty": robust},
        "passes": enough and signs and robust,
    }


if __name__ == "__main__":
    data = {site: analyze(Path(sys.argv[1]), site) for site in (field.BEN, field.MAL)}
    Path(sys.argv[2]).write_text(json.dumps(data, allow_nan=False, indent=2) + "\n")
    for site, row in data.items():
        print(site, row["guards"], row["checks"]["all"]["optical"])
        for k, r in row["checks"].items():
            if r.get("supported"):
                print(
                    k,
                    r["visits"],
                    r["supported"],
                    round(r["observed"]["median_ratio"], 3),
                    [
                        (
                            m,
                            round(a["median_ratio"], 3),
                            a["higher_even_reduced"],
                            a["sign_changes"],
                        )
                        for m, a in r["hypothetical_lab"].items()
                    ],
                )
