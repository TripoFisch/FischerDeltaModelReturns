"""Repeat all six field diagnostics without external access."""

import json
import platform
import sys
from pathlib import Path

import anchors
import fdmr_store
import identity
import numpy as np
import opening
import parallel
import pyproj
import rasterio
import roadbed
import scipy
from fdmr_adapters import usgs
from fetch import digest

D = Path(__file__).resolve().parent
FILES = (
    "reader.json",
    "identity.json",
    "parallel.json",
    "road.json",
    "anchors.json",
    "opening.json",
)


def check(cache, terrain, out):
    assert out.resolve() != D
    out.mkdir(exist_ok=True)
    identity.audit(cache, out)
    identity.assess(cache, out)
    parallel.run(cache, out)
    roadbed.run(cache, terrain, out)
    anchors.run(cache, out)
    opening.report(cache, out)
    proof = {}
    for file in FILES:
        if (D / file).is_file():
            assert (D / file).read_bytes() == (out / file).read_bytes(), file
        proof[file] = digest(out / file)
    for p in D.iterdir():
        if p.suffix in (".py", ".md"):
            proof[p.name] = digest(p)

    def read(file):
        return json.loads((out / file).read_bytes())

    c = read("identity.json")
    assert len(c) == 2 and all(len(s["pairs"]) == 21 for s in c.values())
    z = read("road.json")
    assert len(z["records"]) == 10 and all(
        len(m["variants"]) == 10 for m in z["records"].values()
    )
    mass = 0
    worst = 0.0
    controls = read("anchors.json")
    for label, m in controls.items():
        assert len(m["records"]) == ({"year": 69, "earlier": 10}[label])
        for i, r in m["records"].items():
            assert i not in m["folds"][r["fold"]]["training"]
            for _, a, b in r["pred"].values():
                if a is None:
                    continue
                mass += 1
                assert a >= 0 and b >= 0
                worst = max(worst, abs(a + b - r["q"]))
    compare = read("opening.json")
    assert len(compare["older"]) == 5
    for scope, group in [
        ("year", compare["sweeps"]),
        *((k, v["records"]) for k, v in compare["older"].items()),
    ]:
        for i, r in group.items():
            f = r["fold"]
            assert i not in compare["plans"][f]["training"]
            for label, (stage, a, b) in r["pred"].items():
                mass += 1
                assert a >= 0 and b >= 0
                worst = max(worst, abs(a + b - r["q"]))
                if scope in ("year", "all"):
                    old = controls["year" if scope == "year" else "earlier"]["records"][
                        i
                    ]["pred"]
                    if label.startswith("initial_"):
                        assert r["pred"][label] == old[label[8:]]
                    if label == "prior":
                        assert stage == old["existing_join"][0]
                        assert [a, b] == old["open"][1:]
    assert worst < 1e-7
    receipt = {
        "hashes": proof,
        "balance_checks": mass,
        "max_balance_error_m3s": worst,
        "reader": digest(Path(usgs.__file__)),
        "store": digest(Path(fdmr_store.__file__)),
        "environment": [
            platform.python_version(),
            np.__version__,
            scipy.__version__,
            pyproj.__version__,
            rasterio.__version__,
        ],
    }
    identity.write(out / "verified.json", receipt)
    if (D / "verified.json").exists():
        assert (D / "verified.json").read_bytes() == (
            out / "verified.json"
        ).read_bytes()
    print("Verified", mass, worst)


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Enable assertions")
    check(*map(Path, sys.argv[1:]))
