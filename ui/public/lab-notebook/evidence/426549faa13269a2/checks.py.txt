"""Check the frozen budgets and optionally verify a newly built paired run."""

from pathlib import Path
import json
import math
import sys

HERE = Path(__file__).resolve().parent


def verify(root):
    def read(name):
        path = root / (name + ".json")
        r = json.loads(path.read_bytes())
        if root != HERE:
            assert r == json.loads((HERE / path.name).read_bytes()), name
        return r

    assert len(read("sources")) == 11
    old = read("old-cells")
    smaller = read("smaller")
    new = read("new-cells")
    assert len(new) == 85 and new.keys() == old.keys() == smaller.keys()
    for src in (old, smaller, new):
        print(
            "cell failures",
            sum(abs(v["delta"]) > 1e-8 for v in src.values()),
            "worst",
            max(abs(v["delta"]) for v in src.values()),
        )
    assert sum(abs(v["delta"]) > 1e-8 for v in old.values()) == 36
    assert max(abs(v["delta"]) for v in smaller.values()) > 1e20
    for v in new.values():
        assert abs(v["delta"]) < 1e-8
        assert all(-1e-12 <= x <= 1 + 1e-12 for x in v["c"])
        if "target" in v:
            assert abs(v["target"] - v["c"][0]) < 1e-12
    for kind in ("river", "steps"):
        old = read("old-" + kind)
        new = read("new-" + kind)
        assert old.keys() == new.keys()
        if kind == "river":
            assert len(new) == 64
            for k, r in new.items():
                if k.startswith("deep"):
                    for key in r:
                        if key != "lengths":
                            assert math.isclose(
                                old[k][key], r[key], rel_tol=1e-10, abs_tol=1e-8
                            ), (k, key)
                assert (
                    r["min"] >= -1e-6 and r["max"] <= 1 + 1e-6 and r["peak_ground"] > 0
                )
                if k.endswith("-1"):
                    assert r["min"] >= 1 - 1e-6
                if "float64" in k:
                    assert r["relative"] < 1e-8
            for ty in ("float64", "float32"):
                for source in (old, new):
                    a = [v for k, v in source.items() if ty in k and k.endswith("-0")]
                    print(
                        ty,
                        "failures",
                        sum(x["relative"] > 1e-8 for x in a),
                        "worst",
                        max(x["relative"] for x in a),
                    )
        else:
            assert len(new) == 26
            for k, v in new.items():
                if k.endswith("-error"):
                    assert "no convergence" in v and old[k] == v
                elif k.endswith("-driver"):
                    assert new[k.removesuffix("driver") + "all"] == v
                    assert max(v["water"], v["bank"]) < 1e-5
                    assert abs(v["min"] - 1) < 1e-8 and abs(v["max"] - 1) < 1e-8
                    if not v["split"]:
                        # Vary only the endpoint transfer rule. The independent
                        # thin tracer fix can differ by roundoff across versions.
                        end = k.removesuffix("driver") + "last"
                        assert v == new[end] and old[k] == old[end]
                        for field in ("water", "bank", "initial", "enter", "leave"):
                            assert v[field] == old[k][field]
                        assert abs(v["final"] - old[k]["final"]) < 1e-8
                    else:
                        assert (
                            v["split"] == v["parts"]
                            and old[k]["parts"] == 0
                            and old[k]["water"] > 1.0
                        )
            good = [v for k, v in new.items() if k.endswith("-driver") and v["split"]]
            print(
                "divided runs",
                len(good),
                "affected records",
                sum(v["split"] for v in good),
                "max corrected",
                max(v["water"] for v in good),
            )
    particles = read("parcels")
    assert len(particles) == 48
    for v in particles.values():
        assert len(v["counts"]) == 60 and max(v["counts"]) == v["peak"]
        assert v["low"] >= 1 - 1e-10 and v["high"] <= 1 + 1e-10
    print(
        "particle runs with entry",
        sum(v["peak"] > 0 for v in particles.values()),
        "and decline",
        sum(v["last"] < v["peak"] for v in particles.values()),
    )


if __name__ == "__main__":
    assert __debug__
    verify(Path(sys.argv[1]) if len(sys.argv) > 1 else HERE)
