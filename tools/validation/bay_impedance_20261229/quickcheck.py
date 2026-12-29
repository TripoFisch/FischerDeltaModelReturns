"""Verify frozen inputs, same-support decisions and the two retained arithmetic misses."""

import json
from hashlib import sha256
from pathlib import Path


def read(name):
    return json.loads(Path(name + ".json").read_bytes())


def digest(path):
    f = Path(path)
    assert f.name == path
    b = f.read_bytes()
    if f.suffix in (".py", ".md", ".json", ".sha256"):
        b = b.replace(b"\r\n", b"\n")
    return sha256(b).hexdigest()


def locks():
    manifests = sorted(Path().glob("*.sha256"))
    for file in manifests:
        for line in file.read_text().splitlines():
            h, name = line.split("  ", 1)
            assert digest(name) == h, name
    print(len(manifests), "registered manifests verified")


def runs():
    trial = read("wave")["trial"]
    assert trial["direct"]["matched"] == trial["rows"] == 97
    assert trial["state"]["shallow_steps"] == 0
    dev = read("development")
    group = dev["result"]["algorithms"]
    assert group["stale"]["counts"]["strict"] == 2999
    assert group["scale"]["counts"]["strict"] == 2816
    assert group["direct"]["counts"]["wrong"] == 56
    assert {k for k, v in group.items() if v["pass"]} == {
        "direct",
        "degree2",
        "iterate",
    }
    for name in ("boundary", "scaled"):
        assert group[name]["counts"]["strict"] == 0
        assert group[name]["maxima"]["residual"] > 0.001
    assert dev["transfer"] == "degree2"
    engine = read("engine")
    total = 0
    arithmetic = read("arithmetic")
    evidence = read("evidence")
    assert arithmetic["fixture"]["native"] != arithmetic["fixture"]["wide"]
    for key, rows, shallow in (
        ("trial", 97, 0),
        ("original", 506, 163),
        ("sleeve", 127, 44),
        ("full", 32, 11),
    ):
        if key != "trial":
            row = read("reserve-" + key)
            controls = row["reference"]
            assert controls["rows"] == controls["direct"]["matched"] == rows
            assert controls["state"]["shallow_steps"] == shallow
            methods = row["result"]["algorithms"]
            assert methods["iterate"]["samples"] == rows - shallow
            assert methods["iterate"]["pass"]
            assert methods["iterate"]["maxima"]["residual"] < 1.0e-7
            if key == "original":
                assert not methods["degree2"]["pass"]
                assert methods["degree2"]["maxima"]["residual"] > 0.001
            else:
                assert not row["forecast_modes_allowed"] and "degree2" not in methods
        failed = 2 if key == "original" else 0
        for t in engine[key]["tests"]:
            assert t["count"] == rows
            assert t["direct_misses"] == t["candidate_misses"] == failed
            assert t["passed"] == (not failed)
            assert t["max_velocity"] < 1.0e-6 and t["incremental_flux"] < 1.0e-3
            assert t["times"]["B"]["steps"]["iterative"] == rows - shallow
        for method, v in arithmetic[key]["metrics"].items():
            assert v["n"] == rows * 31 and not v["released"]
            assert v["strict"] == (failed if method == "native" else 0)
        assert len(evidence[key]["verified"]["native"]["failures"]) == failed
        assert not evidence[key]["verified"]["wide"]["failures"]
        total += rows * 31
    assert evidence["original"]["verified"]["native"]["failures"] == [
        [98, 13],
        [404, 13],
    ]
    assert len(engine["original"]["tests"]) == 3
    sec = engine["original"]["median"]
    print(total, "section-times, two native strict flags, none after widening")
    print(
        "Measured whole-call reduction %.2f percent" % (100 * (1 - sec["B"] / sec["A"]))
    )
    print("New runtime measurements may differ.")


def profiles():
    test = read("trial")["cases"]["original"]
    assert test["local"]["max_tangent_jump"] > 0.25
    assert test["quadratic"]["old_misses"] == 5141
    assert not test["quartic"]["old_misses"]
    assert all(not v["passes"] for v in test.values())
    raw = read("challenge")["cases"]["original"]["local"]
    assert raw["locations"]["dynamic"]["wrong"] == 1
    assert raw["locations"]["center"]["wrong"] == 0
    assert not any(v["passes"] for v in read("shear")["development"].values())
    for key in ("energy", "cap"):
        item = read("interior")["trial"][key]
        assert not item["passes"] and item["forty"]["ratio"] > 2.0

    x = read("tangent")
    t = x["trial"]
    assert (
        t["joint"]["passes"] and not t["free"]["passes"] and not t["bounded"]["passes"]
    )
    assert x["sleeve"]["joint"]["passes"] and x["full"]["joint"]["passes"]
    assert not x["original"]["joint"]["passes"]
    assert x["original"]["joint"]["common"]["locations"]["dynamic"]["wrong"] == 1
    launch = read("launch")
    for key in ("trial", "original", "sleeve", "full"):
        for method in ("center", "micro", "certificate", "quadrature"):
            r = launch[key][method]
            assert (
                r["valid"]
                and r["inactive"]
                == r["interrupted"]
                == r["displaced"]
                == r["wrong"]
                == 0
            )
            assert r["below_micron"] == 0
    assert launch["original"]["certificate"]["below_mm"] == 1
    assert launch["original"]["reference"]["wrong"] == 1
    print("Joint sign exception retained. One sub-millimeter guarded step.")


if __name__ == "__main__":
    locks()
    runs()
    profiles()
