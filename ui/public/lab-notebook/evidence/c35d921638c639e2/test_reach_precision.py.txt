"""A small tributary and a small diversion must survive the network day writer."""

from dataclasses import replace
from pathlib import Path

import numpy as np
import pytest
from fdmr_plugins.transport import Network, reach, state

native = pytest.importorskip("fdmr_py")


def fields(folder: Path):
    result = {}
    for path in sorted(folder.glob("*.fdf")):
        _, _, n, _, _, _, _, records = native.read_field_file(str(path))
        for field, _, data in records:
            result.setdefault(field, []).append(np.array(data).reshape(-1, n))
    return {key: np.concatenate(rows) for key, rows in result.items()}


@pytest.mark.parametrize("name", ["area", "inflow", "export", "withdrawal"])
def test_same_transfers_on_one_or_two_days(tmp_path, name):
    net = Network(4, [0, 1, 2], [1, 2, 3], [100.0] * 3, [0.0] * 3)
    # Changing the largest cross-section or diversion during a day should
    # never change how much water the adjacent shallow channel carries.
    scale = np.array([10.0, 10.0, 50000.0, 50000.0])
    tiny = np.array([0.002, 0.003, 0.004, 0.005])
    area = np.column_stack([scale, tiny, np.zeros(4)])
    flows = np.column_stack([scale, tiny, -scale, -tiny, -scale, -tiny])
    w = state.State(
        86400 - 2 * 900,
        900,
        np.repeat(area[:, :, None], 2, axis=2),
        100 * area,
        np.empty((4, 0)),
        np.empty((4, 0)),
        flows,
    )
    for offset in (0, 3600):
        reach.write(
            net,
            replace(w, t0=w.t0 + offset),
            tmp_path / str(offset),
            [0, 1] * 3,
            [False] * 6,
            [False, False, True, True, False, False],
        )
    two = fields(tmp_path / "0")
    one = fields(tmp_path / "3600")
    np.testing.assert_array_equal(two[name][:, 1], tiny.astype("f4"))
    np.testing.assert_array_equal(one[name], two[name])
