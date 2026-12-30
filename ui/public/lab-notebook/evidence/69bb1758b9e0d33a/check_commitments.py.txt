import numpy as np
import pytest
from commitments import classify, nearest, volume


def test_distance():
    d = nearest(5, [(0, 1, 4.0), (1, 3, 5.0), (0, 3, 12.0), (1, 2, 7.0)], [0])
    np.testing.assert_allclose(d[:4], [0.0, 4.0, 11.0, 9.0])
    assert np.isinf(d[4])


def test_precedence():
    terms = {"none": ["*"], "drain": ["dicu_.*"], "river": ["river"]}
    assert classify(terms, "dicu_port") == "drain"
    assert classify(terms, "river") == "river"
    assert classify(terms, "river_q") == "none"
    with pytest.raises(ValueError):
        classify({}, "river")


def test_load():
    a = volume(np.array([10.0, -20.0, 0.0]), np.array([1.0, 2.0, 3.0]))
    np.testing.assert_allclose(a, [0.003, 0.006, 3.0, 10.0 / 3.0])


def test_compound_nodes():
    from commitments import named_node

    assert named_node(("facility", 4)) is None
    assert named_node(np.int64(35)) == 35
