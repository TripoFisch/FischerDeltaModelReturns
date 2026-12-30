"""One control for starvation after a previously identified issue changes form.

Only the synthetic service changes. The test uses the same selection rules,
publication checks, timing and common-hour windows as the primary matrix.
"""

import json
import sys
from pathlib import Path
from unittest.mock import patch

import renewal_cases
from outage_series import POLICIES, run_once, summary, verify


def additional_guard():
    ordinary = renewal_cases.disturbance

    def offline_after_rejection(case, hour, kind):
        if kind == "salinity" and 11 <= hour < 25:
            return "down"
        return ordinary(case, hour, kind)

    report = {"inputs": verify(), "cases": {}}
    with patch.object(renewal_cases, "disturbance", offline_after_rejection):
        for label in POLICIES:
            rows = run_once(label, "different_failure")
            report["cases"][label] = {
                "summary": summary(rows),
                "attempts": [
                    {
                        k: row[k]
                        for k in (
                            "hour",
                            "wanted",
                            "requests",
                            "failed",
                            "malformed",
                            "state",
                            "public_issue",
                            "public_end",
                            "coverage_count",
                            "files",
                            "retained_bytes",
                        )
                    }
                    for row in rows
                ],
            }
    return report


if __name__ == "__main__":
    output = additional_guard()
    with Path(sys.argv[1]).open("x", encoding="utf-8") as f:
        json.dump(output, f, indent=2, sort_keys=True, allow_nan=False)
        f.write("\n")
    for label, case in output["cases"].items():
        print(label, case["summary"])
