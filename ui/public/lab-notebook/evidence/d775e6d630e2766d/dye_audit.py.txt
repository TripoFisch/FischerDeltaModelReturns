"""Independent mass and headline-fate audit from public raw replay archives."""

from __future__ import annotations

import argparse
import hashlib
import json
import tarfile
from datetime import UTC, datetime
from pathlib import Path

import numpy as np


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def values(row):
    mass = row["released"]
    bay, coast = row["meshes"]
    gate = row["golden_gate"]
    return {
        "current_outside_gate": (
            bay["in_water"] - bay["inside_mouth"] + coast["in_water"]
        )
        / mass,
        "coast_current": coast["in_water"] / mass,
        "ever_exited": gate["ever_exited"] / mass,
        "ever_returned": gate["ever_returned"] / mass,
        "delta_current": row["networks"][0]["in_water"] / mass,
        "suisun_carquinez_current": gate["now_suisun_carquinez"] / mass,
        "san_pablo_current": gate["now_san_pablo"] / mass,
        "outer_model_loss": row["mesh_to_sea"] / mass,
        "coast_entry_gross_mass": coast["released"],
        "coast_return_gross_mass": coast["handed_on"],
    }


def run(result_path, archives, output):
    result = json.loads(result_path.read_text(encoding="utf-8"))
    expected = {case["name"]: case for case in result["cases"]}
    assert len(expected) == 128
    raw = {}
    for archive in archives:
        with tarfile.open(archive, "r:gz") as package:
            for member in package.getmembers():
                path = Path(member.name)
                if path.suffix != ".jsonl" or path.stem not in expected:
                    continue
                data = package.extractfile(member).read()
                if path.stem in raw:
                    assert raw[path.stem] == data
                raw[path.stem] = data
    assert set(raw) == set(expected), sorted(set(expected) - set(raw))
    checks, ledgers, maximum = 0, 0, 0.0
    all_cases = {}

    def compare(actual, wanted):
        nonlocal checks, maximum
        checks += 1
        maximum = max(maximum, float(abs(actual - wanted)))
        assert np.isclose(actual, wanted, rtol=0, atol=1e-12), (actual, wanted)

    ledger_keys = (
        "in_water",
        "canal_in_water",
        "canal_exported",
        "network_to_sea",
        "mesh_to_sea",
        "exported",
        "diverted",
        "lost_at_join",
        "unsupported_at_join",
    )
    for name, data in raw.items():
        case = expected[name]
        assert hashlib.sha256(data).hexdigest() == case["source_sha256"]
        rows = [json.loads(line) for line in data.splitlines()]
        assert [r["hours"] for r in rows] == list(range(1, int(case["duration_h"]) + 1))
        previous_exit = previous_return = 0
        for row in rows:
            assert row["released"] == 4096
            assert all(np.isfinite(row[k]) and row[k] >= 0 for k in ledger_keys)
            compare(sum(row[k] for k in ledger_keys), 4096)
            compare(row["accounted"], 4096)
            assert (
                row["lost_at_join"]
                == row["unsupported_at_join"]
                == row["mesh_to_sea"]
                == 0
            )
            g = row["golden_gate"]
            assert previous_exit <= g["ever_exited"] <= 4096
            assert previous_return <= g["ever_returned"] <= g["ever_exited"]
            previous_exit, previous_return = g["ever_exited"], g["ever_returned"]
            ledgers += 1
        panels = {key: values(rows[int(key) - 1]) for key in case["panels"]}
        for key, metrics in panels.items():
            for metric, value in metrics.items():
                compare(value, case["panels"][key][metric])
        all_cases[name] = panels
    assert ledgers == 41856
    pairs = {}
    for case in expected.values():
        key = (case["site"], case["phase_hour"], case["mode"], case["seed"])
        pairs.setdefault(key, {})[case["branch"]] = case
    assert len(pairs) == 64 and all(
        set(pair) == {"control", "E3"} for pair in pairs.values()
    )
    unchanged = {
        metric: 0
        for metric in values(json.loads(next(iter(raw.values())).splitlines()[0]))
    }
    for pair in pairs.values():
        for metric in unchanged:
            a = all_cases[pair["control"]["name"]]["168"][metric]
            b = all_cases[pair["E3"]["name"]]["168"][metric]
            unchanged[metric] += int(a == b)
    summaries = {}
    for site in ("chipps", "delta", "richmond_deep", "gate_inside"):
        for mode in ("diffusive", "advection"):
            cohort = [
                p for key, p in pairs.items() if key[0] == site and key[2] == mode
            ]
            for panel in ("72", "168", "tail"):
                actual = {}
                for metric in unchanged:
                    differences = []
                    for pair in cohort:
                        control, candidate = pair["control"], pair["E3"]
                        key = (
                            str(int(control["duration_h"]))
                            if panel == "tail"
                            else panel
                        )
                        differences.append(
                            all_cases[candidate["name"]][key][metric]
                            - all_cases[control["name"]][key][metric]
                        )
                    actual[metric] = {
                        "mean": float(np.mean(differences)),
                        "min": min(differences),
                        "max": max(differences),
                    }
                    for statistic, value in actual[metric].items():
                        compare(
                            value,
                            result["summary"][site][mode]["paired"][panel][metric][
                                statistic
                            ],
                        )
                summaries[f"{site}/{mode}/{panel}"] = actual
    answer = {
        "created_utc": datetime.now(UTC).isoformat(),
        "passed": True,
        "cases": 128,
        "hourly_ledgers": ledgers,
        "scalar_checks": checks,
        "maximum_absolute_discrepancy": maximum,
        "day7_unchanged_pairs_out_of64": unchanged,
        "paired_summaries": summaries,
        "source_sha256": sha(__file__),
        "input_sha256": {str(p): sha(p) for p in [result_path, *archives]},
        "limitations": [
            "Recomputed all raw mass ledgers and ten headline-fate metrics at 72 h, 168 h and the shared calendar endpoint, plus all paired group means and ranges. This is not an independent rerun of the particle engine.",
            "Exact legacy-control parity remains a separately retained prior-input comparison; the prior legacy JSONL files are not reconstructed by this audit.",
            "Three seeds and four release phases measure numerical variation, not environmental uncertainty. Physical E3 eligibility and shared timestep screens remain failed.",
        ],
    }
    output.write_text(json.dumps(answer, indent=2) + "\n", encoding="utf-8")
    print(
        json.dumps(
            {
                k: answer[k]
                for k in (
                    "passed",
                    "cases",
                    "hourly_ledgers",
                    "scalar_checks",
                    "maximum_absolute_discrepancy",
                )
            }
        )
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--results", type=Path, required=True)
    parser.add_argument("--archives", type=Path, nargs="+", required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    run(args.results, args.archives, args.output)
