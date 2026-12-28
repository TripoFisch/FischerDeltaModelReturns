"""Local regression tests for physical and numerical controls."""

import importlib.util
import json
from pathlib import Path
from types import SimpleNamespace

import numpy as np

HERE = Path(__file__).resolve().parent


def module(name):
    spec = importlib.util.spec_from_file_location(
        "local_" + name, HERE / (name + ".py")
    )
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


lanes = module("lanes")


def test_memory_advects_in_the_water_direction():
    n = 7
    u = np.ones(n)
    h = np.full(n, 5.0)
    old = np.zeros(n)
    old[3] = 1
    eq = np.zeros(n)
    y = lanes.adapted(old, eq, u, h, 10, 20)
    r = lanes.adapted(old, eq, -u, h, 10, 20)
    assert 0 < y[4] < y[3] < 1 and y[2] == 0
    np.testing.assert_allclose(y, r[::-1])
    np.testing.assert_equal(lanes.adapted(old, eq, 0 * u, h, 10, 20), old)
    np.testing.assert_equal(lanes.adapted(eq, eq, u, h, 10, 20), eq)


def test_reverse_turn_retains_a_signal():
    z = np.zeros(8)
    u = np.ones(8)
    h = 6 * u
    eq = np.r_[np.full(4, 0.02), np.full(4, -0.02)]
    result = lanes.adapted(z, eq, u, h, 15, 300)
    assert result[4] > 0 and eq[4] < 0 and result[-1] < 0
    np.testing.assert_allclose(lanes.adapted(z, -eq, u, h, 15, 300), -result)


def test_ring_is_positive_conservative_and_mirror_symmetric():
    rng = np.random.default_rng(519)
    v = rng.uniform(4, 100, (4, 6))
    c = rng.uniform(0, 35, (4, 6))
    order = [2, 1, 0, 5, 4, 3]

    def flow(v, c, sign):
        return lanes.circulation(
            v,
            c,
            130.0,
            38.0,
            np.full(4, 1.7),
            np.full(4, 0.007),
            np.full(4, sign * 0.012),
            300.0,
        )

    y = flow(v, c, 1)
    assert np.all(y >= c.min()) and np.all(y <= c.max())
    np.testing.assert_allclose((y * v).sum(1), (c * v).sum(1), rtol=1e-12)
    np.testing.assert_allclose(
        y, flow(v[:, order], c[:, order], -1)[:, order], rtol=1e-12
    )
    np.testing.assert_allclose(flow(v, np.ones_like(c), 1), 1.0, rtol=1e-12)


def test_do_not_conflate_donors_at_confluence():
    net = SimpleNamespace(n=np.ones(4), end_node=np.array([3, 3, 3, 3, 2, 2, 2, 0]))
    g = module("run_grouped").identity(net, [[0, 1, 3]])
    np.testing.assert_equal(g, [0, 0, 2, 0, 4, 4, 6, 7])
    # Two rivers enter node 2, a split branch has two separate legs.
    flows = np.array([0, 0, 0, 0, 4, 6, 3, 2.0])
    np.testing.assert_equal(np.bincount(g, flows, minlength=8)[g][4:], [10, 10, 3, 2])


def test_profile_is_partition_not_extra_water():
    data = json.loads((HERE / "sections.json").read_bytes())
    for sites in lanes.SITES.values():
        for key in sites:
            for h in (1, 0):
                for neutral in (True, False):
                    a, k, w = lanes.profile(data[key], h, neutral)
                    assert w > 0 and np.min(a) > 0 and np.min(k) > 0
                    np.testing.assert_allclose([sum(a), sum(k)], 1.0)
                    ends = np.array([42.0, -12.0])
                    split = a[:, None] * (ends - ends.mean()) + k[:, None] * ends.mean()
                    np.testing.assert_allclose(split.sum(0), ends)
                    np.testing.assert_allclose(
                        split[:, 0] - split[:, 1], a * (ends[0] - ends[1])
                    )
                    if neutral:
                        np.testing.assert_array_equal(a, k)


def test_canal_branches_preserve_drain_flux_under_reversal():
    data = json.loads((HERE / "canal-sections.json").read_bytes())
    q = np.array([[110, 104], [103, 102], [105, 110]], float)
    for h in ("0", "1"):
        a, k = map(np.array, [data[h]["area"], data[h]["flow"]])
        assert min(a) > 0 and min(k) > 0
        for sign in (-1, 1):
            each = (
                a[:, None, None] * (q - q.mean()) + k[:, None, None] * q.mean()
            ) * sign
            np.testing.assert_allclose(each.sum(0), q * sign)
            np.testing.assert_allclose(
                each[:, :-1, 1] - each[:, 1:, 0], a[:, None] * np.array([1, -3]) * sign
            )


def test_conservative_arms_and_numerical_equivalence():
    table = json.loads((HERE / "paired.json").read_bytes())
    assert len(table) == 6
    for case, r in table.items():
        d = r["max_abs_change"]
        assert d["group-partition"] < 1e-5
        if case.endswith("river"):
            assert d["group-neutral"] < 1e-5
        for b in json.loads((HERE / (case + ".json")).read_bytes())["records"].values():
            assert b["residual"] < 1e-6 and b["minimum"] >= 0
            assert b.get("max_exchange_error", 0) < 1e-10
            assert b.get("max_node_error", 0) < 1e-9


def test_recompute_scores():
    import subprocess
    import sys

    subprocess.run([sys.executable, "-B", str(HERE / "check_shapes.py")], check=True)
