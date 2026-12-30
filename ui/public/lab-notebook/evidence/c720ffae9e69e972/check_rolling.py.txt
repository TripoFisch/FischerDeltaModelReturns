import numpy as np
from frontier import STEP, Panel
from phase_at_issue import CLOCKS, episode
from phase_projection import before, medians, predict, repeated
from rolling_flow import verify


def sample(x, delay=0):
    return Panel("demo", "flow", "usgs", 0, 0, x, np.arange(len(x)) * STEP + delay)


def test_supported_median():
    n = np.nan
    x = np.array(
        [[1.0, n, n, n], [n, 1.0, 3.0, n], [1.0, n, 4.0, 2.0], [1.0, 6.0, 3.0, 5.0]]
    )
    assert medians(x).tolist() == [0.0, 2.0, 2.0, 4.0]
    assert repeated(np.array([1.0, 1.0, 1.0, 0.0]), x).tolist() == [
        False,
        False,
        True,
        False,
    ]


def test_no_later_source_or_missing():
    p = sample(np.arange(100.0))
    a = p.ready(None)
    i = np.array([[60, 62, 65]])
    q = before(p, a, i, np.array([[62 * STEP]]))
    assert np.all(q[0, :2] == [60.0, 62.0]) and np.isnan(q[0, 2])


def test_previous_episode_equivalence():
    q = 150 + np.sin(np.arange(600) * 2 * np.pi / 49.6) * 300
    p = sample(q, STEP)
    fc = predict(p, None)
    for j in (145, 241, 441, 531):
        _, old, _, target, _ = episode(p, fc.d, j, CLOCKS["full"])
        assert np.array_equal(fc.target[j, :4], target)
        assert np.allclose(fc.path["recurring"][j, :4], old)
    assert verify(p, fc, 1)["raw"]["wins"] == 0


def test_hidden_future_no_score_adjustment():
    q = np.sin(np.arange(580) * 0.12)
    a = predict(sample(q, STEP), None)
    q[500:] = 100.0
    b = predict(sample(q, STEP), None)
    for k, x in a.path.items():
        assert np.array_equal(x[:499], b.path[k][:499])
    assert not len(predict(sample(np.full(6, np.nan)), None).swing)
