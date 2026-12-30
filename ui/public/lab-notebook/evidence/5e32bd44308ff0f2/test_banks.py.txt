import numpy as np
import shapely as sh

from bank_widths import sample, quality, loss


def test_connected_width_and_river_direction():
    a = sh.LineString([(0., 0.), (100., 0.)])
    w = sh.box(-5., -5., 105., 5.) | sh.box(-5., 10., 105., 20.)
    widths = sample(a, w, 10., 10.)
    np.testing.assert_allclose(widths, np.full(9, 10.))
    assert loss(widths) == [0., 0.]
    wider = w | sh.box(45., -10., 105., 5.)
    x = sample(a, wider, 10., 10.)
    y = sample(a.reverse(), wider, 10., 10.)
    np.testing.assert_allclose(x, y[::-1])
    np.testing.assert_allclose(loss(y), loss(x)[::-1])
    assert loss(x)[0] > 0 and loss(x)[1] == 0.


def test_spacing_gaps_and_thresholds():
    assert np.allclose(loss(np.array([1., 2.])), [4 / 9, 0.])
    assert loss(np.array([1., np.nan, 2.])) == [0., 0.]
    assert quality(np.ones(4), 1.)["reasons"] == ["short"]
    assert quality(np.r_[np.nan, np.ones(9)], 1.)["reasons"] == []
    assert quality(np.r_[np.nan, np.ones(8)], 1.)["reasons"] == ["gaps"]
    assert quality(np.r_[4., np.ones(8)], 1.)["reasons"] == ["outlier"]
    assert quality(np.ones(10), 3.)["reasons"] == ["scale"]


def test_missing_or_clipped_chords():
    line = sh.LineString([(0., 0.), (100., 0.)])
    for water in [sh.box(-10., -100., 110., 10.), sh.box(-10., 1., 110., 7.)]:
        assert np.isnan(sample(line, water, 10., 5.)).all()
