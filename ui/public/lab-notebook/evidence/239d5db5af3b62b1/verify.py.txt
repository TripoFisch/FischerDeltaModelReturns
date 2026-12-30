"""Offline validation of public-window checksums and out-of-winter exclusions."""

import json
import sys
from pathlib import Path

import connect
import numpy as np
import pools
import storage
import survey
import transfer
from acquire import PREVIOUS, D
from fetch import digest
from score import save


def verify(source, target, out):
    assert out.is_dir() and not out.resolve().is_relative_to(D.parents[2])
    z = np.arange(40, dtype=float).reshape(5, 8)[::-1].copy()
    flag = (z % 3 == 1).astype(float)
    for rule in ("south", "north", "low", "crest"):
        rank = connect.front(z, flag, rule)
        for i in range(z.size):
            assert not connect.isolated(rank <= i, rule == "south").any()
    for exponent in (1, 5 / 3):
        for dt in (1800, 3600):
            x, q = storage.step(storage.VOLUME, 100.0, exponent, storage.VOLUME, dt)
            assert np.isclose(x, storage.VOLUME) and np.isclose(q, 100.0)
            x, q = storage.step(0.0, 0.0, exponent, storage.VOLUME, dt)
            assert x == q == 0.0
            x, q = storage.step(1.0, 0.0, exponent, storage.VOLUME, dt)
            assert x >= 0 and np.isclose(q * dt + x, 1.0)
    for file, expected in json.loads((D / "sources.json").read_bytes())[
        "previous"
    ].items():
        assert digest(PREVIOUS / file) == expected
    for action, products in [
        (transfer.replay, ["transfer", "metrics", "sources"]),
        (survey.inspect, ["survey"]),
        (storage.replay, ["budgets", "storage"]),
        (connect.replay, ["positions"]),
        (pools.replay, ["pools"]),
    ]:
        action(source, target, out)
        for stem in products:
            assert digest(D / (stem + ".json")) == digest(out / (stem + ".json")), stem
    tests = 0
    setups = json.loads((D / "transfer.json").read_bytes())
    for sample in setups.values():
        for d, entry in sample.items():
            assert all(k[:4] != d[:4] for k in entry["training"])
            if entry["prior"]:
                assert entry["prior"] < d and entry["prior"][:4] == d[:4]
            for row in entry["groups"].values():
                for fp, fn in row["counts"].values():
                    assert (
                        0 <= fp <= row["n"] - row["water"] and 0 <= fn <= row["water"]
                    )
                    tests += 1
    rates = json.loads((D / "positions.json").read_bytes())
    for yr, allsets in rates["training"].items():
        assert all(k[:4] < yr for k in allsets["prior"])
    for d, areas in rates["dated"].items():
        for methods in areas.values():
            for method, counts in methods.items():
                for g, (fp, fn, off, captured) in counts.items():
                    row = setups["65"][d]["groups"][g]
                    assert (
                        0 <= fp <= row["n"] - row["water"] and 0 <= fn <= row["water"]
                    )
                    assert 0 <= captured <= off
                    if method != "ground" and not method.endswith("-open"):
                        assert off == 0
                    tests += 1
    record = {
        "count_checks": tests,
        "front_checks": 160,
        "steps": 12,
        "sha256": {
            p.name: digest(p)
            for p in sorted(D.iterdir())
            if p.suffix in (".json", ".py") and p.name != "verified.json"
        },
    }
    if (D / "verified.json").exists():
        assert record == json.loads((D / "verified.json").read_bytes())
    save(out, "verified.json", record)
    print(tests, "count checks. All eight artifacts reproduced.")


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Enable assertions")
    verify(*map(Path, sys.argv[1:]))
