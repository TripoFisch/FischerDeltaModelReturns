"""A channel network can start at steady flow without fixing its subsequent split."""

from unittest.mock import patch

import numpy as np
import pytest

from fdmr_plugins import open_network as op


def drive(tmp_path, head="up", gate=False, q=500.0):
    cfg = {
        "network": {"manning": 0.025, "dt_s": 300, "theta": 0.6, "top": 8},
        "junctions": [
            {"id": "up", "inflow": {"source": "x", "site": "river"}},
            {"id": "fork"},
            {"id": "sea", "stage": {"source": "x", "site": "sea"}},
            {"id": "other", "inflow": {"source": "x", "site": "river"}},
            {"id": "other-sea", "stage": {"source": "x", "site": "other-sea"}},
        ],
        "pools": [{"id": "lake", "opening_m2": 900}],
    }
    if head is not None:
        cfg["network"]["steady_from"] = head
    if gate:
        cfg["gates"] = [
            {
                "id": "g",
                "from": "fork",
                "to": "sea",
                "width_m": 20,
                "sill": -6,
                "coef": 1,
                "rule": "close-at-level",
                "close_at": [{"station": "sea", "level": 3}],
            }
        ]
    built = {
        "datum": "m",
        "channels": [],
        "pools": [{"id": "lake", "junction": "fork", "area_m2": 5e6, "bed": -2}],
    }
    for cid, u, v, w in (
        ("in", "up", "fork", 250),
        ("left", "fork", "sea", 100),
        ("right", "fork", "sea", 200),
        ("else", "other", "other-sea", 250),
    ):
        section = dict(z=[-8, 0, 8], w=[w] * 3, p=[w, w + 16, w + 32])
        built["channels"].append(
            {
                "id": cid,
                "from": u,
                "to": v,
                "length_m": 12_000,
                "sections": [section] * 5,
            }
        )

    def forcing(src, sid, key, a, b):
        value = q if sid == "river" else float(sid == "other-sea")
        return [(t, value) for t in range(a, b + 1, 300)]

    with patch.object(op, "load", return_value=(cfg, built)):
        return op.drive(tmp_path, "tidal", forcing, 1_800_000_000, 288)


def test_equilibrium_balances_the_fork_and_pool_and_leaves_other_components_at_rest(
    tmp_path,
):
    d = drive(tmp_path)
    cold = drive(tmp_path, None)
    z, state, pools = d.run.initial
    assert z[0] > z[1] > z[2] == 0.0
    assert pools[0] == [z[1], 0.0]
    assert z[3:] == [1.0, 1.0]
    assert state[3] == cold.run.initial[1][3]
    assert cold.run.initial[0][:3] == [0.0] * 3
    assert d.run.stage == cold.run.stage and d.run.inflow == cold.run.inflow
    left, right = state[1][1][0], state[2][1][0]
    assert 0.0 < left < right < 500
    assert left + right == pytest.approx(500, abs=0.1)
    # A change after t0 affects the outlets. The pool remains connected.
    d.run.inflow[0][1][12:] = [650.0] * (288 - 12)
    out = op.simulate(d)
    assert out["end_q"][-1, 1:3, 1].sum() > 600
    assert np.ptp(out["pool_z"][:, 0]) > 0.01
    assert d.run.t0 + 300 == out["times"][0]


@pytest.mark.parametrize(
    "head,gate,error", [("fork", False, "inflow junction"), ("up", True, "ungated")]
)
def test_unsupported_steady_starts_are_rejected(tmp_path, head, gate, error):
    with pytest.raises(ValueError, match=error):
        drive(tmp_path, head, gate)


def test_steady_start_with_no_river_flow_remains_at_rest(tmp_path):
    d = drive(tmp_path, q=0.0)
    assert d.run.initial[0][:3] == [0.0] * 3
    assert np.max(abs(op.simulate(d)["end_q"][:, :3])) < 1e-8
