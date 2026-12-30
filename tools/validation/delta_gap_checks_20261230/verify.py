"""Audit the synthetic gap controls and the saved Rust test transcript."""

import hashlib
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
SRC = Path("crates/fdmr-compute/src")
PRIOR = "f3ad3be56097c5abd658e4a649dd38f228287645"
FILES = [SRC / "series.rs"] + [
    SRC / "network" / (name + ".rs") for name in ("mod", "routing", "backward")
]


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def extract(testlog):
    # Retain the synthetic outcomes, without local absolute paths or threads.
    text = testlog.read_text()
    names = re.findall(r"^test network::gaps::(\w+) \.\.\.", text, re.MULTILINE)
    failed = re.findall(r"^    network::gaps::(\w+)$", text, re.MULTILINE)
    count = re.search(r"test result: (?:ok|FAILED)\. (\d+) passed; (\d+) failed;", text)
    assert count and (int(count[1]), int(count[2])) == (
        len(names) - len(failed),
        len(failed),
    )
    lines = [
        re.sub(r"^test network::gaps::\w+ \.\.\. ", "", line)
        for line in text.splitlines()
    ]
    prefixes = (
        "node gap ",
        "reverse gap ",
        "link gap ",
        "continuous ",
        "partial ",
        "resumed=",
        "channel snapshot ",
        "pool snapshot ",
        "stale pool ",
        "unsupported sediment ",
    )
    return {
        "total": len(names),
        "failures": sorted(failed),
        "measurements": sorted(line for line in lines if line.startswith(prefixes)),
    }


def validate(report):
    for name, expected in report["sha256"].items():
        assert sha(ROOT / name) == expected, name
    assert report["baseline"] == PRIOR
    old, corrected = (report[k] for k in ("before", "after"))
    assert old["total"] == 10 and len(old["failures"]) == 8
    assert corrected["total"] == 10 and not corrected["failures"]
    for tag in ("node gap", "reverse gap", "link gap"):
        assert tag + " retained=0.36328125" in old["measurements"]
        assert tag + " retained=1" in corrected["measurements"]
    for mode in ("true", "false"):
        label = f"continuous link={mode} retained=0.36328125"
        assert label in old["measurements"] and label in corrected["measurements"]
    assert "channel snapshot before=NaN middle=NaN after=16" in old["measurements"]
    assert "channel snapshot before=16 middle=18 after=16" in corrected["measurements"]
    assert "pool snapshot before=10 after=10" in corrected["measurements"]
    assert report["extended"]["failures"] == [
        "quality_gap_cannot_display_a_stale_sediment_value"
    ]
    assert "unsupported sediment t=1350 value=15" in report["extended"]["measurements"]
    assert "unsupported sediment t=1350 value=NaN" in report["final"]["measurements"]
    assert "unsupported sediment t=2250 value=NaN" in report["final"]["measurements"]
    assert report["final"]["total"] == 18 and not report["final"]["failures"]
    assert report["release_passed"] >= 142
    print(
        "Validated initial and follow-up cases and",
        report["release_passed"],
        "release controls",
    )


def record(folder):
    sources = [
        *FILES,
        SRC / "network/gaps.rs",
        HERE.relative_to(ROOT) / "routing.md",
        HERE.relative_to(ROOT) / "fields.md",
        Path(__file__).resolve().relative_to(ROOT),
    ]
    release = (folder / "release.log").read_text()
    count = re.search(r"test result: ok\. (\d+) passed; 0 failed;", release)
    assert count and "FAILED" not in release
    data = {
        "baseline": PRIOR,
        "prior_sha256": {str(p): sha(folder / "before" / p) for p in FILES},
        "sha256": {str(p): sha(ROOT / p) for p in sources},
        "release_passed": int(count[1]),
        **{
            name: extract(folder / (name + ".log"))
            for name in ("before", "after", "extended", "final")
        },
    }
    validate(data)
    with (HERE / "result.json").open("x") as f:
        f.write(json.dumps(data, indent=2, sort_keys=True) + "\n")


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Use an interpreter with assertions enabled")
    if len(sys.argv) == 3 and sys.argv[1] == "--record":
        record(Path(sys.argv[2]))
    report = json.loads((HERE / "result.json").read_bytes())
    validate(report)
    if len(sys.argv) == 2:
        assert extract(Path(sys.argv[1])) == report["final"]
        print("The focused rerun matched all stored cases.")
