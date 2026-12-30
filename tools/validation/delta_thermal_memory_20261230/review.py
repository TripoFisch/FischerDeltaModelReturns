"""Recheck the published aggregates and print common support, without private data."""

import hashlib
import json
import math
from pathlib import Path
from statistics import mean

HERE = Path(__file__).resolve().parent
SIX = ("08-19", "09-03", "10-03", "10-18", "11-02", "11-19")


def load(path):
    return json.loads(path.read_bytes())


def review(name, controls=None):
    data = load(HERE / f"{name}-report.json")
    audit = load(HERE / f"{name}-audit.json")
    assert tuple(data["by_issue"]) == SIX and tuple(audit["by_issue"]) == SIX
    prior = HERE.parent / "delta_quality_paths_20261230/wired.json"
    assert hashlib.sha256(prior.read_bytes()).hexdigest() == data["baseline_sha256"]
    receipts = load(prior)
    groups = {}
    counts = {"matches": 0, "held": 0}
    for day, case in data["by_issue"].items():
        item = audit["by_issue"][day]
        assert item["control_hash"] == receipts[day]["heat_sha256"]
        assert item["forcing"] == receipts[day]["checks"]["operated_quality"]["inputs_sha256"]
        assert item["issue"] == receipts[day]["origin"]
        assert item["end"] - item["issue"] == 3600 * (332 if day == "11-19" else 336)
        assert all(d["last"] <= item["issue"] for d in item["donors"].values() if "difference" in d)
        assert all(b["relative_error"] <= 1.0e-7 for b in item["budgets"].values())
        targets = []
        for fold in item["groups"].values():
            assert set(fold["targets"]).isdisjoint(fold["sources"])
            assert set(fold["targets"] + fold["sources"]) == set(item["stations"])
            targets.extend(fold["targets"])
        assert sorted(targets) == sorted(item["stations"])
        assert len(case["stations"]) >= 3
        groups[day] = []
        for site, row in case["stations"].items():
            n = row["all"]["base"]["n"]
            assert n >= 48 and all(score["n"] == n for score in row["all"].values())
            assert sum(v["base"]["n"] for v in row["parts"].values()) == n
            assert ("hold" in row["all"]) == (row["prior"] is not None)
            counts["matches"] += n
            if row["prior"] is not None:
                counts["held"] += n
                assert item["issue"] - 25 * 3600 <= row["prior"] <= item["issue"]
            if controls is not None:
                old = controls["by_issue"][day]["stations"][site]
                assert old["all"]["base"] == row["all"]["base"]
                assert old["all"].get("hold") == row["all"].get("hold")
            groups[day].append({"all": row["all"], **row["parts"]})
    scores = data["summary"]
    assert counts == {"matches": 43219, "held": 42602}
    assert counts["held"] == scores["shared_n"]
    print(name, counts)
    for label in ("all", *scores["segments"]):
        periods = [[row[label] for row in rows if label in row] for rows in groups.values()]
        paired = [[d for d in days if "hold" in d] for days in periods]
        expected = scores["equal"] if label == "all" else scores["segments"][label]
        for k, value in expected.items():
            check = mean(mean(s[k]["rmse"] for s in subset) for subset in periods)
            assert math.isclose(check, value, rel_tol=1e-12)
        common = {k: mean(mean(s[k]["rmse"] for s in subset) for subset in paired) for k in scores["shared"]}
        if label == "all":
            for k, value in common.items():
                assert math.isclose(value, scores["shared"][k], rel_tol=1e-12)
        print(
            " ",
            label,
            sum(s["hold"]["n"] for d in paired for s in d),
            {k: round(value, 4) for k, value in common.items()},
        )
    return data


if __name__ == "__main__":
    pulse = review("pulse")
    network = review("network", pulse)
    if any(network["summary"]["checks"][mode]["meets_all"] for mode in ("D", "E")):
        review("combined", network)
