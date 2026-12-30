"""Review published evidence and small synthetic cases without observation caches."""

import json
from pathlib import Path
import numpy as np
from pool import mixture, weights, adaptive
from analog import match, features
from support import earlier, KEYS
from tails import assess
from fishing import inside, probabilities
from decay import envelopes
from calibrate import calibrated

HERE = Path(__file__).resolve().parent


def test_units():
    packets = [
        {"previous": np.array([1.0, 2.0]), "key": KEYS[0], "site": "MAL"},
        {"previous": np.array([3.0]), "key": KEYS[0], "site": "RVB"},
        {"previous": np.array([4.0]), "key": KEYS[1], "site": "MAL"},
    ]
    w = weights(packets, lambda p: True)
    np.testing.assert_array_equal(w, [0.25, 0.25, 0.5])
    assert mixture(packets, w, 0.5) == 3.0 and mixture(packets, w) == 4.0
    assert adaptive(packets, 1) == 0
    np.testing.assert_array_equal(
        assess(np.array([-2.0, 0.0, 3.0]), [-1, 0, 1])[:, 2], [12, 2, 22]
    )
    assert inside(9.0, [9.0, 24.0]) and inside(24.0, [9.0, 24.0])
    assert not inside(8.99, [9.0, 24.0])
    days = [dict(key=k, site="MAL", model={"previous": 10.0}, y=11.0) for k in KEYS[:3]]
    p = probabilities(days, {"previous": 9.0}, "TRN", [10.0, 12.0])
    assert p["previous"] == 0 and p["previous_partial"] == 1.0
    train = [dict(previous=np.array([1.0]), site="MAL", key=k) for k in KEYS[:3]]
    for item in train:
        item.update(base=item["previous"], hold=item["previous"])
    out, proof = calibrated(train, "MAL", [dict(adaptive=0.0, partial=0.0)] * 3)
    assert not proof["ratio_ok"] and out["add"] == out["ratio"]
    assert np.all(envelopes(np.array([24.0, 168.0, 169.0]))["sine"] == 0.0)


def test_time():
    rows = [
        dict(key=k, band="first", time=np.array([i]), end=i)
        for i, k in enumerate(KEYS[:4])
    ]
    r = dict(origin=3, band="first", key=KEYS[3])
    assert len(earlier(rows, r)) == 3
    rows[0]["end"] = 3
    try:
        earlier(rows, r)
    except AssertionError:
        pass
    else:
        raise AssertionError("Accepted an incomplete window")
    x = features({"thermal": np.ones(120), "travel": np.ones(120) * 2})
    assert x.shape == (2, 5)
    np.testing.assert_array_equal(x[0], x[1])
    w, n = match(
        (np.array([0.5, 0.5]), np.array(["a", "b"]), x, x.std(axis=0), None),
        x[0],
        range(5),
    )
    np.testing.assert_array_equal(w, [0.5, 0.5])
    assert n == 2.0


def test_tables():
    for mode in ("pool", "calibrate", "analog", "tails"):
        d = json.loads((HERE / (mode + ".json")).read_bytes())
        assert all(v["n"] == v["late"] for v in d["availability"].values())
        for k, r in d["overall"].items():
            assert r["n"] == 26382 and not d["passed"][k]
            assert np.isclose(r["n"] * (1 - r["coverage"]), r["colder"] + r["warmer"])
            for name in ("dates", "sites", "leads"):
                items = [v[k] for v in d[name].values()]
                assert sum(s["n"] for s in items) == r["n"]
                for f in ("width", "score", "coverage"):
                    assert np.isclose(sum(s["n"] * s[f] for s in items) / r["n"], r[f])
    fish = json.loads((HERE / "fishing.json").read_bytes())["results"]
    for k, v in fish.items():
        t = v["overall"]
        assert t["n"] == 263 and not t["enough"]
        assert all(not row["passes"] for row in v["checks"].values())
        for method, a in t["methods"].items():
            assert sum(b["n"] for b in a["reliability"]) == t["n"]
            assert np.isclose(
                sum(r["methods"][method]["brier"] * r["n"] for r in v["dates"].values())
                / t["n"],
                a["brier"],
            )
    decay = json.loads((HERE / "decay.json").read_bytes())
    assert not any(v["passes"] for v in decay["checks"].values())
    assert (
        decay["scores"]["week_two"]["gate"] == decay["scores"]["week_two"]["previous"]
    )
    for key, values in decay["omitted_prior"].items():
        assert list(values) == list(KEYS[: KEYS.index(key)])


if __name__ == "__main__":
    test_units()
    test_time()
    test_tables()
    print(
        "Checked time boundaries, analogue support, mixing, edge cases and all six studies."
    )
