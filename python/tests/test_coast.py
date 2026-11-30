"""The coastal reach's publish (fdmr_runner.coast, #113, #114)."""

import numpy as np

from fdmr_runner import coast


def test_the_wind_is_kept_for_what_floats_and_only_the_checks_own_field_dropped():
    hours = {t: {"u": np.zeros(3), "wind_u": np.ones(3), "wind_v": np.ones(3), "temperature_top": np.zeros(3)} for t in (0, 3600)}
    coast.for_checks_only(hours)
    assert all(set(h) == {"u", "wind_u", "wind_v"} for h in hours.values())
