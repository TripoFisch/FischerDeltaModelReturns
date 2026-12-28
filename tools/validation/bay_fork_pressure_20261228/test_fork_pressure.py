"""Regression tests using the historical snapshots. No private package required."""

import hashlib
import importlib.util
import json
import subprocess
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent


def local(name):
    spec = importlib.util.spec_from_file_location(
        "research_" + name, HERE / (name + ".py")
    )
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def test_drain_with_a_different_mobile_concentration():
    m = local("marsh")
    dry = np.zeros(2)
    vol = np.array([10.0, 15.0])
    bank = np.array([3.0, 7.0])
    c = np.array([8.0, 4.0])
    mass, c2 = m.exchange(dry, dry, c, vol, bank)
    np.testing.assert_array_equal(c, c2)
    np.testing.assert_array_equal(mass, c * bank)
    # After freshening, released salt must come from the bank.
    empty, out = m.exchange(mass, bank, dry, vol - bank, dry)
    np.testing.assert_array_equal(empty, dry)
    np.testing.assert_allclose(out * vol, mass)


def test_monotone_storage_and_uniform_salinity():
    m = local("marsh")
    geom = json.loads((HERE / "marsh-geometry.json").read_bytes())
    for code in ["489", "490"]:
        a = geom[code]
        z = np.linspace(0.35, 3.0, 400)
        v = 1e6 * z
        n = len(a["core_m2"])
        for arm in ["fill", "two_m", "higher", "lower", "neutral"]:
            curve = m.curve(a, geom["stages"], arm, z, v)
            water = np.linspace(1.0e5, 3.0e6, 251) / n
            stored = np.stack([m.storage(curve, q) for q in water])
            assert (np.diff(stored, axis=0) >= 0).all()
            assert (stored < water[:, None]).all()
            if arm == "neutral":
                assert not stored.any()
            else:
                assert stored[-1].min() > 0
            c = np.full(n, 10.0)
            old = np.zeros(n)
            for bank, vol in zip(stored[::-1], water[::-1], strict=True):
                _, c = m.exchange(old * 10.0, old, c, vol - old, bank)
                np.testing.assert_allclose(c, 10.0)
                old = bank


def test_mixed_groups_and_flow_reversal():
    f = local("stagger").ordered
    assert f(10, 20, 5, 25, 400, 400) == 0
    assert f(0, 0, 0, 0, 0, 0) == 0
    assert f(20, 10, 30, 0, 200, 500) == 0
    for a, b, u, v in [(20, 10, 10, 20), (8, 12, 16, 4), (10, 10, 10, 10)]:
        base = (a * 500 + b * 200) / (a + b)
        change = f(a, b, u, v, 500, 200)
        assert f(b, a, v, u, 200, 500) == -change
        north = base + change / u
        south = base - change / v
        assert north <= 500 + 1e-9 and south >= 200 - 1e-9
        assert np.isclose(u * north + v * south, 500 * a + 200 * b)
        if u <= a:
            assert np.isclose(north, 500)
        if v <= b:
            assert np.isclose(south, 200)


def test_pressure_sensitivity():
    table = json.loads((HERE / "planar.json").read_bytes())
    for s in ["SUT", "SSS"]:
        for dx in [4, 6, 8]:
            run, blocked = [table[f"{s}-{dx}-{n}-cross"][0] for n in [0, 1]]
            assert run["quantile"] == blocked["quantile"] == 0.5
            assert run["mean_mm"][0] < 0 < blocked["mean_mm"][0]
            if dx > 4:
                with np.load(HERE / f"{s}-{dx}-plan.npz") as f:
                    assert (
                        np.isfinite(f["u"]).all() and (f["h"] + f["surface"] > 0).all()
                    )
                    assert f["active"].sum() == len(f["surface"])
                    assert f["probes"].sum(1).min() >= 3


def test_side_channel_order():
    rows = json.loads((HERE / "arms.json").read_bytes())
    assert len(rows) == 9
    for row in rows:
        p = row["arms"]
        assert p["118"]["span"][0] > p["116"]["span"][1] > p["114"]["span"][1]
        assert p["118"]["offset"] > 0 > p["116"]["offset"]


def test_paired_evidence():
    # Keep neighbouring research directories off the caller's import path.
    for name in ["check_forks.py", "supply.py", "stagger.py"]:
        subprocess.run([sys.executable, "-B", str(HERE / name), "--check"], check=True)


def test_sealed_results():
    receipt = json.loads((HERE / "receipts.json").read_bytes())
    for name, value in receipt["evidence"].items():
        assert hashlib.sha256((HERE / name).read_bytes()).hexdigest() == value
