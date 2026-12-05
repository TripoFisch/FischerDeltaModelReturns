import numpy as np
import pytest

from tools.validation.particle_step_isolation.score import checked_metrics, difference


def test_fixed_support_and_mass_are_required_before_fraction_comparison():
    with pytest.raises(ValueError, match="336"):
        checked_metrics([], 0)
    rows = [{"hours": h, "t": h*3600, "released": 4000} for h in range(1, 337)]
    with pytest.raises(ValueError, match="Release"):
        checked_metrics(rows, 0)


def test_difference_retains_mean_signed_maximum_and_fixed_panels():
    a, b = np.zeros(336), np.zeros(336)
    a[167], b[71] = .75, .25
    value = difference(a, b)
    assert value["time_mean_absolute"] == pytest.approx(1/336)
    assert value["mean_signed"] == pytest.approx(.5/336)
    assert value["maximum_absolute"] == .75
    assert value["panels_signed"] == {"72": -.25, "168": .75, "336": 0.}
