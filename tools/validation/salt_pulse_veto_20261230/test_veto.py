import numpy as np
import pytest
from pulse_clock import CORE, CYCLE
from pulse_veto import consistent, older, votes


def test_disjoint():
    x = np.arange(673, dtype=float)
    a = older(x)
    np.testing.assert_allclose(a, 673 + CORE - CYCLE * np.arange(4, 7)[:, None])
    assert a.max() < 673 + 9 - 3 * CYCLE
    x[300] = np.nan
    assert np.isnan(older(x)).sum() == 2
    with pytest.raises(ValueError):
        older(x[:400])


@pytest.mark.parametrize(
    "a,b,ok",
    [
        ((1, 2), (0, 4), 1),
        ((-1, 0), (-2, -3), 1),
        ((2, 0), (0, 0), 0),
        ((0, 0), (1, 2), 0),
        ((-1, 1), (2, 1), 0),
        ((1, 0), (-3, 0), 0),
    ],
)
def test_direction(a, b, ok):
    assert (
        consistent(
            dict(zip(("wave", "limb"), a, strict=True)),
            dict(zip(("wave", "limb"), b, strict=True)),
        )
        == ok
    )


def test_projection():
    control = np.linspace(200.0, 500.0, 82)
    delta = np.sin(control) * 3
    samples = control + np.array([0.2, 0.6, 1.2])[:, None] * delta
    votes1, weight = votes(samples + 350.0, control, delta)
    assert votes1 == 1 and weight == pytest.approx(0.6)
    samples[1, :21] = np.nan
    votes1, weight = votes(samples, control, delta)
    assert votes1 == 0 and weight == pytest.approx(0.2)
    samples[0] = np.nan
    assert votes(samples, control, delta) == (0, 0)


def test_flat():
    assert votes(np.ones((3, 82)), np.arange(82), np.ones(82)) == (0, 0)
