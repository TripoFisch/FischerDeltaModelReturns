"""Correct the pre-score synthetic below-floor test without editing the forecast."""

from pathlib import Path
from unittest.mock import patch

import numpy as np

import recession as r


def checks():
    uid = Path("correction.sha256")
    for line in uid.read_text().splitlines():
        h, name = line.split("  ", 1)
        assert Path(name).name == name and r.a.sha(Path(name)) == h
    n = np.arange(15)
    release = r.response(130.0, 0.8, 30.0, n)
    inventory = (release - 30.0) / (1.0 - 0.8)
    residual = np.max(abs(np.diff(inventory) + (release - 30.0)[:-1]))
    assert residual < 1.0e-10
    assert (r.response(-20.0, 0.3, 40.0, n) == -20.0).all()
    assert (r.reservoir(np.full(28, -5.0), 0)[0] == -5.0).all()
    assert (r.reservoir(np.arange(28), 0)[0] == 27.0).all()
    below = 100.0 * 0.98 ** np.arange(28)
    keep, base, _ = r.reservoir(below, 2)
    assert below[-1] < base and (keep == below[-1]).all()
    above = np.r_[np.zeros(10), 100.0 * 0.98 ** np.arange(18)]
    drain, floor, rate = r.reservoir(above, 2)
    assert above[-1] > floor and np.all(np.diff(drain) < 0.0)
    np.testing.assert_allclose(rate, 0.98)
    return {
        "inventory_residual": residual,
        "below_last": below[-1],
        "below_floor": base,
        "above_rate": rate,
        "above_floor": floor,
        "above_last": above[-1],
        "correction": r.a.sha(uid),
    }


if __name__ == "__main__":
    with patch.object(r, "checks", checks):
        r.main()
