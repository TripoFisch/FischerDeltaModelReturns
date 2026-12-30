"""Synthetic coverage accounting on both complete and interrupted cycles."""

from __future__ import annotations

import json
import sys
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory

from fdmr_runner import cycle, drivers, stepstat
from proposal import baseline, candidate
from sea_cycle_fixture import CASES, MISSING, ROOT, run


def digest(path):
    return sha256(Path(path).read_bytes()).hexdigest()


def study():
    with TemporaryDirectory() as scratch:
        control = baseline(Path(scratch))
        before = run(CASES, control)
        baseline_hash = digest(control.__file__)
    with TemporaryDirectory() as scratch:
        isolated = candidate(Path(scratch))
        after = run(CASES, isolated)
        proposal_hash = digest(isolated.__file__)
    expected = [
        c.label
        for c in CASES
        if c.wants_sea()
        and c.reach == "sea"
        and not any(r["id"] == c.reach for r in before[c.label]["reaches"])
    ]
    changed = []
    for case in CASES:
        label = case.label
        original, proposed = before[label], after[label]
        for key in ("runner_status", "steps", "reaches", "river"):
            if original[key] != proposed[key]:
                raise AssertionError(f"Changed {key} in {label}")
        if original != proposed:
            changed.append(label)
    return {
        "sources": {
            "cycle": digest(cycle.__file__),
            "drivers": digest(drivers.__file__),
            "stepstat": digest(stepstat.__file__),
            "publisher": baseline_hash,
            "proposed_publisher": proposal_hash,
            "ui": digest(ROOT / "ui/src/ui/forecastStatus.ts"),
            "region": digest(ROOT / "regions/test-colorado/region.toml"),
            "geometry": digest(ROOT / "regions/test-colorado/river.json"),
        },
        "configured_missing_standard_key": expected,
        "changed": changed,
        "baseline_missing_message": sum(
            before[k]["message"] == MISSING for k in expected
        ),
        "proposed_missing_message": sum(
            after[k]["message"] == MISSING for k in expected
        ),
        "before": before,
        "after": after,
    }


if __name__ == "__main__":
    report = study()
    with Path(sys.argv[1]).open("x", encoding="utf-8") as f:
        json.dump(
            report, f, sort_keys=True, indent=2, ensure_ascii=False, allow_nan=False
        )
        f.write("\n")
    for key, row in report["before"].items():
        print(
            key, row["status"], row["problems"], "->", report["after"][key]["message"]
        )
