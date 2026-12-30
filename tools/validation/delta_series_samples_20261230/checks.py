"""Verify every offset, sign and path against the two integration targets."""

import json
import math
import statistics
import sys
from pathlib import Path


def check(root):
    rows = json.loads((root / "offsets.json").read_bytes())
    assert (
        len(
            {
                (
                    r["shape"],
                    r["minutes"],
                    r["direction"],
                    r["offset"],
                    r["sign"],
                    r["anchor"],
                    r["method"],
                )
                for r in rows
            }
        )
        == len(rows)
        == 5760
    )
    assert all(math.isfinite(r["m"]) for r in rows)
    for k in (1, 15):
        print(
            k,
            "minute samples | direction, method, n, misses (source, represented mean, aligned source), maximum errors (source, mean), mean absolute source error",
        )
        for direction in (1, -1):
            for name in ["published", "held", "limited", "cut", "integral"]:
                cases = [
                    r
                    for r in rows
                    if r["minutes"] == k
                    and r["direction"] == direction
                    and r["method"] == name
                ]
                assert len(cases) == 288
                exact = [abs(r["m"] - r["truth"]) for r in cases]
                coarse = [abs(r["m"] - r["coarse"]) for r in cases]
                zero = [abs(r["m"] - r["truth"]) for r in cases if not r["offset"]]
                print(
                    direction,
                    name,
                    len(cases),
                    sum(x > 0.1 for x in exact),
                    sum(x > 0.1 for x in coarse),
                    sum(x > 0.1 for x in zero),
                    round(max(exact), 5),
                    round(max(coarse), 5),
                    round(statistics.mean(exact), 4),
                )
                if name in ("integral", "cut"):
                    assert max(coarse) < 0.1
                    if k == 1:
                        assert max(exact) < 0.1
    for name in ("before", "after"):
        lines = (root / (name + ".txt")).read_text().splitlines()[1:]
        assert len(lines) == 12
        for case in ("finite", "missing", "absent", "between"):
            tests = [
                list(map(int, line.split()[2:]))
                for line in lines
                if line.split()[1] == case
            ]
            assert len(tests) == 3
            counts = list(map(sum, zip(*tests, strict=True)))
            print(name, case, *counts)
            assert len(set(counts[1:])) == 1
            if name == "after" or case in ("absent", "between"):
                assert counts[1] == 0
            else:
                assert counts[1] > 0


def forks(root):
    rows = json.loads((root / "forks.json").read_bytes())
    assert (
        len(rows)
        == len(
            {
                (r["shape"], r["direction"], r["switch"], r["arrival"], r["method"])
                for r in rows
            }
        )
        == 216
    )
    print(
        "switch method | failures of 24, max error (percentage points), mean error (percentage points), wrong routes on full switch"
    )
    for shape in ("full", "partial", "steady"):
        for method in ("published", "mean", "cut"):
            v = [r for r in rows if r["shape"] == shape and r["method"] == method]
            diff = [abs(sum(r["counts"]) / 3000 - r["expected"]) for r in v]
            print(
                shape,
                method,
                sum(x > 0.03 for x in diff),
                round(max(diff) * 100, 3),
                round(statistics.mean(diff) * 100, 3),
                round(sum(diff) * 3000) if shape == "full" else "-",
            )
            if method == "cut":
                assert max(diff) < 0.03
                if shape == "full":
                    assert sum(diff) == 0


if __name__ == "__main__":
    check(Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).parent)

    forks(Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).parent)
