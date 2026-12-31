import numpy as np
import pytest
from regime import adjust, carry, source, verify_path


def test_uniform_and_reversed():
    h = np.arange(0.0, 118.0)
    q = h * 0 + 1.0
    records = {j: (1.0 + 0.05 * j, j + 5.0) for j in range(12)}
    assert source(h, -q, records, 1) is None
    v = source(h, q, records, 1)
    c = np.arange(1.0, 119.0)
    out, _ = adjust(h, 4, c, v, None)
    assert np.array_equal(out["steady"], out["main"]) and np.array_equal(
        out["local"], out["main"]
    )
    assert np.array_equal(out["span"], out["memory"])
    assert all(np.array_equal(c[:29], y[:29]) for y in out.values())


def test_common_and_branch_separation():
    h = np.arange(0.0, 120.0)
    records = {j: (3.0 + j / 10, 5.0 + j) for j in range(12)}
    q = np.where(h < 60, 10.0, 20.0)
    common = source(h, q, records, 1)
    branch = source(h, 20 + q * 0, records, 1)
    out, _ = adjust(h, 3, 100 + h, common, branch)
    assert out["main"][-1] > out["local"][-1]
    assert out["main"][-1] == pytest.approx((219 + out["steady"][-1]) / 2)
    assert out["span"][-1] == 219.0
    assert np.allclose(carry(h, np.ones(len(h))), 1 - np.exp(-h / 25.0))


def test_no_disconnected_paths():
    elements = [{"id": i, "up": i, "down": i + 1} for i in range(414, 423)]
    elements.extend([{"id": 366, "up": 423}, {"id": 365, "up": 422}])
    assert verify_path({"elements": elements})[-1] == 366
    elements[3]["up"] = 330
    with pytest.raises(ValueError):
        verify_path({"elements": elements})
