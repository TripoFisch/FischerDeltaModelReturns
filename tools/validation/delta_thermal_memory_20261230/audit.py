"""Compile small audit files next to scratch model arrays. Never export the gauge archive."""

import json
import sys
from pathlib import Path

from evaluate import WINDOWS
from memory import GROUPS, RHO_CP, SITES, digest
from network import FOLDS


def collect(folder, network, modes=None):
    report = json.loads((folder / "report.json").read_bytes())
    if modes is None:
        modes = "DEF" if network else "ABC"
    folds = FOLDS if network else GROUPS
    totals = {
        "pathways": 0,
        "skipped": [],
        "eligible_donors": 0,
        "valid_readings": 0,
        "later_retrievals": 0,
        "max_relative": 0.0,
        "max_update_error": 0.0,
        "max_restart_error": 0.0,
        "max_joules": 0.0,
        "max_change": 0.0,
    }
    archive = {}
    for k in WINDOWS:
        scores = report["by_issue"][k]
        assert digest(folder / (k + ".npz")) == scores["pairs_sha256"]
        audit = archive[k] = json.loads((folder / (k + ".json")).read_bytes())
        for d in audit["donors"].values():
            if "difference" in d:
                assert d["last"] <= audit["issue"] and d["first"] >= audit["issue"] - 25 * 3600
                totals["eligible_donors"] += 1
                totals["valid_readings"] += d["n"]
                totals["later_retrievals"] += d["later_retrievals"]
        for b in audit["budgets"].values():
            totals["max_relative"] = max(
                totals["max_relative"],
                b["relative_error"],
                b.get("bed_relative", 0.0),
                b.get("combined_relative", 0.0),
            )
        assert len(audit["groups"]) == len(folds)
        for i, expected in enumerate(folds):
            fold = audit["groups"][str(i)]
            assert tuple(fold["targets"]) == expected
            assert set(fold["sources"]) == set(SITES).difference(expected)
            for mode in modes:
                details = fold["modes"][mode]
                if "skipped" in details:
                    totals["skipped"].append([k, i, mode, details["skipped"]])
                    continue
                totals["pathways"] += 1
                for stat, name in (
                    ("max_change", "peak"),
                    ("max_update_error", "relative_update_error"),
                    ("max_joules", "adjustment_J"),
                ):
                    totals[stat] = max(totals[stat], abs(details[name]))
                # Check the numerical runner actually restarted with the declared heat change.
                start = audit["budgets"][mode + str(i)]["start"]
                warm = audit["budgets"]["warm"]["end"]
                residual = abs(start - warm - details["adjustment_J"] / RHO_CP) / max(1.0, abs(warm))
                totals["max_restart_error"] = max(totals["max_restart_error"], residual)
    if max(totals["max_relative"], totals["max_update_error"], totals["max_restart_error"]) >= 1e-7:
        raise ValueError("Invalid budgets")
    return {"summary": totals, "by_issue": archive}


if __name__ == "__main__":
    print(json.dumps(collect(Path(sys.argv[1]), "--network" in sys.argv), indent=2, allow_nan=False))
