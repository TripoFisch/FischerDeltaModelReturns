import numpy as np
import pytest
from pulse_clock import CORE, CYCLE, NAMES, adjust, choose, earlier, infer

T = np.arange(500.0)
X = 10 + np.sin(T / 7) + 0.4 * np.cos(T / 4.5) + 0.1 * np.sin(T / 2.1)


@pytest.mark.parametrize("lag", [-8, -3, 2, 8])
def test_timing(lag):
    obs = np.tile(X[CORE + lag], (3, 1))
    a = infer(obs, X)
    assert a["wave"] == a["limb"] == lag
    assert a["crossing"] in (0, lag)


def test_disagree():
    y = np.stack([X[CORE + q] for q in [-4, 3, 2]])
    assert not any(infer(y, X).values())
    assert not any(infer(np.ones_like(y), X).values())
    assert not any(infer(y, np.ones_like(X)).values())


def test_minimum():
    y = np.stack([X[CORE + q] for q in [4, 3, 2]])
    assert infer(y, X)["wave"] == 2
    y[1, :21] = np.nan
    assert not any(infer(y, X).values())
    assert choose([np.ones(17)] * 3) == 0


def test_before():
    np.testing.assert_allclose(
        earlier(T), len(T) + CORE - CYCLE * np.arange(1, 4)[:, None]
    )
    a = T.copy()
    a[-50] = np.nan
    assert np.isnan(earlier(a)).sum() == 2
    with pytest.raises(ValueError):
        earlier(T[:120])


def test_known_wave():
    # Synthetic lunar tide in absolute quarter hours relative to issue.
    def series(t):
        return 40 + 5 * np.sin(t * 4 * np.pi / CYCLE) + np.cos(t * 2 * np.pi / CYCLE)

    model = series(T + 1)
    for q in (-4, 0, 4):
        y = series(T - 499 + q)
        assert infer(earlier(y), model)["wave"] == q


def test_signal():
    np.testing.assert_allclose(adjust(T, 3)[55:-55], 0, atol=1.0e-10)
    np.testing.assert_array_equal(adjust(X, 0), 0)
    assert np.isfinite(adjust(X, 8)).all()
    assert len(NAMES) == 3
