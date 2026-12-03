from types import SimpleNamespace
import numpy as np
from fdmr_runner.assimilation import observed
from fdmr_store import Value


def test_analysis_never_rounds_a_future_reading_back_to_issue():
    class Readings:
        def values(self, source, site, parameter, start, end):
            return [v for v in [Value(600, 100, None), Value(601, 900, None)] if start <= v.t < end]

    grid = SimpleNamespace(t0=0, dt=60)
    values = observed(Readings(), [{"source": "test", "site": "a", "parameter": "ec"}],
                      grid, 20, through=600)
    assert values[10, 0] == 100
    assert np.isnan(values[11:, 0]).all()
