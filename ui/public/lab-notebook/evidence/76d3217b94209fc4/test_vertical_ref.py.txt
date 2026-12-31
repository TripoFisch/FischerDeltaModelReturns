from math import sqrt

import pytest
from vertical_ref import correct, offset


def test_sign_and_scale():
    _, z = offset("FPT", "local-NGVD29")
    assert z == pytest.approx(-97.523 * 0.3048)
    assert correct(abs(z), z, z) == pytest.approx(0.0)
    assert correct(sqrt(10.0), -3.0, -2.0) == pytest.approx(sqrt(2.0))


def test_identity_and_rejection():
    assert offset("SDC", "NAVD88") == (0, 0)
    for key in (("FPT", "NAVD88"), ("RYF", "local-NGVD29"), ("SDC", "local-NGVD29")):
        with pytest.raises(ValueError):
            offset(*key)
    with pytest.raises(ValueError):
        correct(1, 2, 0)
