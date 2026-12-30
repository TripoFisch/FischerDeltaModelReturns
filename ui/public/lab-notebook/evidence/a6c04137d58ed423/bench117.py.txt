"""Reproduce controls exactly, keep November-only comparisons on common clocks."""

import json
import shutil
import sys
from pathlib import Path
from unittest.mock import patch

import compare216
from evaluate117 import record
from predecessor import PREFIX
from remap117 import DATES, EARLIER, OLD, PATTERN
from sources117 import PRIOR


def grade(data, names, source="paired"):
    alternatives = tuple(m for m in names if m != source)
    rows = {}
    for d, item in data.items():
        rows[d] = {"sites": {}}
        for site, v in item["sites"].items():
            scores = v["scores"]
            rows[d]["sites"][site] = {"scores": {**scores, "original": scores[source]}}
    with patch.object(compare216, "CASES", alternatives):
        metrics = compare216.grade(rows)
    reference = metrics.pop("original")
    reference.pop("holland_all_three")
    for k in alternatives:
        row = metrics[k]
        # The predecessor experiment has only two eligible starts. Keep every
        # existing requirement but apply "every date" to actual support.
        wins = row.pop("holland_all_three")
        row["holland_pass_dates"] = wins
        lower = all(
            row["errors"][p][metric] < reference["errors"][p][metric]
            for p in ("early", "late", "all")
            for metric in ("mae", "rmse")
        )
        guards = all(
            row["other_four"][metric] < reference["other_four"][metric]
            for metric in ("mae", "rmse")
        )
        ok = bool(set(wins) == set(data) and not row["losses"] and lower)
        if len(rows) == 3:
            assert row["passes_errors"] == ok and row["all_errors_pass"] == (
                ok and guards
            )
        row["passes_errors"] = ok
        row["all_errors_pass"] = bool(ok and guards)
        row["worst"] = max(
            (float(v), site, m)
            for site, change in row["changes_percent"].items()
            for m, v in change.items()
        )
    return {source: reference, **metrics}


def gates(data, extra):
    repeated = ("paired", "cycle", *PATTERN)
    result = {}
    for label, days, names, refs in (
        (
            "three_dates",
            DATES,
            repeated,
            ("paired", "original", "deep_end_100", "cycle"),
        ),
        (
            "november",
            tuple(PREFIX),
            (*repeated, *EARLIER, *extra),
            ("paired", "original", "deep_end_100", "local", "history", "matched"),
        ),
    ):
        subset = {d: data[d] for d in days}
        result[label] = {
            "dates": list(days),
            "count": sum(
                v["observations"]["measured"]
                for day in subset.values()
                for v in day["sites"].values()
            ),
            "benchmarks": {ref: grade(subset, names, ref) for ref in refs},
        }
    return result


def collect(work, old, obs, out, extra):
    controls = json.loads(OLD.read_bytes())
    prior = json.loads(PRIOR.read_bytes())["cases"]
    data = {}
    for day in DATES:
        for name in ("paired", "cycle"):
            folder = work / name
            folder.mkdir(exist_ok=True)
            for suffix in (".json", ".npz", "-node.npz"):
                shutil.copyfile(old / name / (day + suffix), folder / (day + suffix))
        modes = ["paired", "cycle", *PATTERN]
        if day in PREFIX:
            modes.extend([*EARLIER, *extra])
        row = record(work, obs, day, modes, prior)
        for key in ("paired", "cycle"):
            assert row["ledger"][key] == controls[day]["ledger"][key]
            for s, r in row["sites"].items():
                assert r["scores"][key] == controls[day]["sites"][s]["scores"][key]
        for s, r in row["sites"].items():
            for key in ("original", "deep_end_100"):
                r["scores"][key] = prior[day]["sites"][s]["scores"][key]
        data[day] = row
    report = gates(data, extra)
    assert report["three_dates"]["count"] == 17745
    for group, block in report.items():
        print(group, block["count"])
        for key, r in block["benchmarks"]["paired"].items():
            scores = [data[d]["sites"]["HOL"]["scores"][key] for d in block["dates"]]
            hol = [s["error"]["all"]["rmse"] for s in scores]
            e = r["errors"]["all"]
            print(
                "|",
                key,
                "|",
                " | ".join(
                    f"{v:.4f}"
                    for v in [
                        *hol,
                        e["by_site"]["HOL"]["rmse"],
                        e["mae"],
                        e["rmse"],
                        r["other_four"]["rmse"],
                    ]
                ),
                "|",
                r.get("stations_better_both"),
                r.get("stations_worse_both"),
                r.get("all_errors_pass"),
                r.get("worst"),
            )
        for ref, v in block["benchmarks"].items():
            print(ref, [k for k, m in v.items() if m.get("all_errors_pass")])
    print(
        "peak closure",
        max(
            c["closure"]["relative_error"]
            for row in data.values()
            for c in row["ledger"].values()
        ),
    )
    for key, v in (("results", data), ("summary", report)):
        (out / (key + ".json")).write_text(
            json.dumps(v, allow_nan=False, indent=2 if key == "summary" else None)
            + "\n"
        )


if __name__ == "__main__":
    collect(*map(Path, sys.argv[1:5]), sys.argv[5:])
