"""Verify the complete isolated CDEC evidence and summarize comparable cases."""

from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

from replay import PLANS


def additions(row):
    return sum(row["fills"].values())


def verify(study, *, deferred):
    counts = {
        "scenarios": 0,
        "runs": 0,
        "lost_vs_control": {},
        "discarded_supported": {},
    }
    for plan, cases in study.items():
        for case, variants in cases.items():
            counts["scenarios"] += 1
            baseline = variants["control"]
            for name, row in variants.items():
                counts["runs"] += 1
                for key in ("jobs", "url_digest", "changed", "prior_receipts"):
                    assert row[key] == baseline[key], (plan, case, name, key)
                assert 0 <= row["probes"] <= 1
                assert row["spikes_kept"] == 0
                assert row["jobs"] + row["probes"] == sum(row["requests"].values())
                if case in {
                    "ordinary",
                    "partial",
                    "stale",
                    "unknown",
                    "complete",
                    "misaligned",
                }:
                    assert row == baseline and row["probes"] == 0
                if case == "outage":
                    assert additions(row) == 0
                if case not in {"ordinary", "partial", "single-out", "group-out"}:
                    assert row["changed"] == 0
                if plan in {"station-H", "delta-H"} and case in {
                    "recent",
                    "complete",
                    "one-late",
                }:
                    assert row["jobs"] == 0
                # A loss can be hidden by exactly as many gains at a different
                # station. Count each site first, before summing any outcomes.
                lost = sum(
                    max(0, n - row["fills"][site])
                    for site, n in baseline["fills"].items()
                )
                counts["lost_vs_control"].setdefault(name, 0)
                counts["discarded_supported"].setdefault(name, 0)
                if lost:
                    counts["lost_vs_control"][name] += 1
                    counts["discarded_supported"][name] += lost
                if deferred and name in {"defer", "widest"}:
                    assert lost == 0, (plan, case, name)
                    if baseline["probes"]:
                        assert row == baseline
    return counts


def independent(study):
    out = {}
    for name in study[PLANS[0]]["delayed"]:
        out[name] = {}
        for case in ("delayed", "ordinary", "spike", "outage"):
            rows = [study[plan][case][name] for plan in PLANS]
            out[name][case] = {
                "requests": sum(sum(row["requests"].values()) for row in rows),
                "probes": sum(row["probes"] for row in rows),
                "new": sum(additions(row) for row in rows),
                "changed_receipts": sum(row["changed"] for row in rows),
                "prior_receipts": sum(row["prior_receipts"] for row in rows),
            }
    return out


def report(folder):
    def load(name):
        return json.loads((folder / name).read_bytes())

    immediate = load("immediate.json")
    second = load("deferred.json")
    queue = second["cycles"]
    for plan, cases in immediate.items():
        for case, row in cases.items():
            assert row["control"] == queue[plan][case]["control"]
            assert row["grace"] == queue[plan][case]["immediate"]
    source = Path(__file__).resolve().parent
    repo = source.parents[2]
    files = [source / name for name in ("replay.py", "deferred.py", "checks.py")]
    files.extend(
        repo / "python" / rel
        for rel in (
            "fdmr_runner/cycle.py",
            "fdmr_runner/fetch.py",
            "fdmr_adapters/cdec.py",
            "fdmr_store/__init__.py",
        )
    )
    day = second["outage_day"]
    assert day["gauge-H"]["control"]["calls"] == 24
    assert day["gauge-H"]["defer"]["calls"] == 48
    assert day["contested"]["control"] == day["contested"]["defer"]
    return {
        "synthetic": True,
        "first": verify(immediate, deferred=False),
        "second": verify(queue, deferred=True),
        "independent_first": independent(immediate),
        "independent_second": independent(queue),
        "outage_day": day,
        "sha256": {
            str(p.relative_to(repo)): hashlib.sha256(p.read_bytes()).hexdigest()
            for p in files
        },
    }


if __name__ == "__main__":
    print(json.dumps(report(Path(sys.argv[1])), indent=2, sort_keys=True))
