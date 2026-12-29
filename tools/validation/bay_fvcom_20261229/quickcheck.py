"""Offline audit with the original forecast timing index, Python and NumPy."""

import json
import runpy
from hashlib import sha256
from pathlib import Path


def load(key):
    return json.loads(Path(key + ".json").read_bytes())


def check_file(path, digest):
    assert sha256(Path(path).read_bytes()).hexdigest() == digest, path


def checks():
    count = 0
    for ledger in Path().glob("*.sha256"):
        for line in ledger.read_text().splitlines():
            digest, path = line.split("  ", 1)
            assert Path(path).name == path
            check_file(path, digest)
            count += 1
    print(count, "frozen sources and data receipts verified.")
    runpy.run_path("../bay_prism_20261229/quickcheck.py")["scores"]()


def shapes():
    a = load("mesh-audit")
    initial = a["cases"]["unrepaired"]
    active = a["cases"]["active"]
    assert a["fine"]["area_relative"] < 0.005
    for name in ("open", "delta"):
        assert active["edges"][name]["blocked"] == 0
    assert active["sites"]["9414523"]["strict"]
    assert not initial["sites"]["9414523"]["accepted"]
    p = load("pockets")
    original = a["cut"]["area_m2"]
    for name, candidate in p["cases"].items():
        exact = candidate["exact"]
        assert (
            abs(
                candidate["area_m2"]
                - original
                - exact["added_m2"]
                + exact["missing_m2"]
            )
            < 0.01
        )
        assert bool(candidate["pass"]) == all(candidate["grade"].values())
        assert candidate["mesh_edge_components"] == 1
    assert p["cases"]["active"]["mapped_omissions"][0]["reachable_m2"] == 0
    print(
        "Verified survey sizes, footprint area differences, native repair and station support."
    )


def pressure():
    trial = load("analytic")
    assert trial["unlinked_join_rejected"]
    for check in ("uniform", "two_wet"):
        assert trial[check]["peak_velocity_relative_error"] < 1.0e-6
    for pair in trial["waves"].values():
        assert pair["80"]["rms"] < pair["40"]["rms"] and pair["80"]["rms"] < 1.0e-5
    steady = load("steady")
    assert steady["native"]["peak_velocity_relative_error"] < 1.0e-6
    for q in steady.values():
        assert max(q["budget"]["errors"].values()) < 1.0e-7
    count = 0
    for epoch in ("2020", "2022"):
        tests = sorted(Path(".").glob(f"trial-{epoch}-*.json"))
        assert len(tests) == 10
        for p in tests:
            trial = load(p.stem)
            check_file("benchmark.sha256", trial["lock"])
            if p.stem.endswith("-coarse"):
                assert not trial["admissible"] and not trial["support"]["9414523"]
                continue
            assert trial["admissible"] and all(trial["support"].values())
            check_file(trial["file"], trial["sha256"])
            ledger = load(p.stem.replace("trial-", "budget-"))
            assert len(ledger) == 56
            assert max(max(q["errors"].values()) for q in ledger.values()) < 1.0e-7
            for q in ledger.values():
                energy = q["real_power_w"]
                residual = energy["in"] - energy["loss"] - energy["export"]
                assert abs(residual) < 1.0e-6 * max(abs(energy["in"]), 1.0)
            count += len(ledger)
    print(
        "Analytic standing, outgoing and partial-cell tests and",
        count,
        "forcing budgets verified.",
    )


def tests():
    a = load("formal")
    for results in a["water"].values():
        assert (
            results["native"]["parts"]["passes"] and results["native"]["fine"]["passes"]
        )
        assert not results["native"]["control"]["passes"]
        assert not results["north"]["native"]["passes"]
    rows = [
        item["native"]
        for bins in a["currents"].values()
        for item in bins.values()
        if "native" in item and item["native"]["parts"]["eligible"]
    ]
    print(
        len(rows),
        "supported meter records. Passes versus original physical",
        sum(int(v["parts"]["passes"]) for v in rows),
        "versus mixed",
        sum(int(v["mixed"]["passes"]) for v in rows),
    )


if __name__ == "__main__":
    checks()
    shapes()
    pressure()
    tests()
