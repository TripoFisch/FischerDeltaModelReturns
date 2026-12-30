import numpy as np
from shapely import LineString, Point, box
from locations import best, compare, locate, sign_test


def test_projection_and_separate_water():
    line = LineString([(0., 0.), (100., 0.)])
    water = box(-5., -10., 105., 10.) | box(0., 20., 100., 50.)
    p = locate(line, Point(24., -13.), water)
    assert p["width_m"] == 20 and not p["pin_wet"] and p["axis_wet"]
    assert p["shore_m"] == 3 and p["offset_m"] == 13 and p["fraction"] == .24
    assert locate(line.reverse(), Point(24., -13.), water)["fraction"] == .76


def test_interval_is_a_lower_bound_in_both_directions():
    ends = np.array([[2., 4.], [1., -4.], [7., 5.], [4., 4.]])
    obs = np.array([1., 0., 8., 3.])
    estimate = best(ends, obs)
    assert np.array_equal(estimate, [2., 0., 7., 4.])
    for f in np.linspace(0, 1, 41):
        assert np.all(abs(estimate-obs) <= abs(ends @ [1-f, f] - obs) + 1.e-14)


def test_direction_requires_both_ends_and_both_sensors():
    flow = np.array([[-10., -8.], [-1., -16.], [25., -17.], [-8., -10.], [6., 9.]])
    q = np.array([12., 10., 25., 9., -11.])
    v = np.array([.1, .2, .2, -.1, -.2])
    assert sign_test(flow, q, v) == {"n": 4, "opposite": 3, "unavoidable": 2}


def test_stage_centering_and_coverage():
    e = np.ones((1344, 2, 2)) * 2.
    e[:, 1] += 2.
    y = np.ones(1344)
    y[:100] = np.nan
    r = compare(e, y, y, y, {"point": .25})
    assert r["flow"]["all"]["models"]["point"]["sse"] == 1244 * 1.5**2
    assert r["stage"]["all"]["models"]["point"]["sse"] == 0.
    assert r["flow"]["all"]["n"] == 1244 and r["flow"]["covered"]
