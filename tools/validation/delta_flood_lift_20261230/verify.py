"""Run assertions and verify pinned outputs. No network access required."""

import json
import sys
from pathlib import Path

import numpy as np
from fetch import digest
from flats import evaluate
from ground import diagnostics, network
from memory import estimate, order, painting, release, spill
from score import D, run, save, summary


def verify(cache, out):
    assert not out.resolve().is_relative_to(D.resolve())
    assert out.is_dir()
    z = np.array([[1.0, 1.0, 1.0], [2.0, 3.0, 4.0], [0.0, 0.0, 0.0]])
    assert np.all(spill(z)[2] == 2)
    assert np.array_equal(network(z, "N"), spill(z))
    assert np.all(network(z, "SW")[2] == 0)
    assert painting(order(z, z), 4 / 9).sum() == 4
    assert np.isclose(estimate([1, 1, 2, 3], [1, 0, 0.2, 0.8], 1.5), 0.4)
    assert estimate([1, 3], [0.2, 0.4], 4) == 0.4
    assert np.allclose(release([2, 0, 3], 1), [2, 2 / np.e, 3])
    run(cache, out, (1998, 2006, 2011))
    diagnostics(cache, out)
    evaluate(cache, out)
    for f in (
        "details",
        "support",
        "metrics",
        "sources",
        "terrain",
        "sides",
        "optical",
    ):
        p = D / (f + ".json")
        assert digest(p) == digest(out / p.name), f
    details = json.loads((D / "details.json").read_bytes())
    support = json.loads((D / "support.json").read_bytes())
    metrics = json.loads((D / "metrics.json").read_bytes())
    tests = 0
    for variant, groups in details.items():
        assert summary(groups) == metrics[variant]
        for key, rows in groups.items():
            for day, r in rows.items():
                assert support[variant]["support"][day]["indices_m3s"] is not None
                if key.startswith("year"):
                    assert all(t[:4] != day[:4] for t in r["train"])
                assert day not in r["train"]
                if "hold" in r["counts"]:
                    assert r["prior"] < day and r["prior"][:4] == day[:4]
                for fp, fn in r["counts"].values():
                    assert (
                        0 <= fp <= r["n"] - r["observed"] and 0 <= fn <= r["observed"]
                    )
                    tests += 1
    check = {
        "rows_checked": tests,
        "sha256": {
            p.name: digest(p)
            for p in sorted(D.iterdir())
            if p.suffix in (".json", ".py") and p.name != "verified.json"
        },
    }
    if (D / "verified.json").is_file():
        assert check == json.loads((D / "verified.json").read_bytes())
    save(out, "verified.json", check)
    print(tests, "counts checked, seven result files matched")


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Enable assertions")
    verify(Path(sys.argv[1]), Path(sys.argv[2]))
