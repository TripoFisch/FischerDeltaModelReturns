from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from tools.validation.bay_quality_inheritance_20261231 import inherit as trial  # noqa: E402


def test_no_inputs_after_origin_and_no_flat_tide_artifact():
    origin = 20*trial.DAY
    ts = np.arange(origin-10*trial.DAY, origin, 3600)
    y = np.full(len(ts), 10.)
    future = np.arange(1, 120)*3600 + origin
    assert trial.corrections(ts+3600, y, origin, origin, np.ones(26), future) is None
    assert trial.corrections(ts-7*3600, y, origin, origin, np.ones(26), future) is None
    z = trial.corrections(ts, y, origin, origin, 3*np.ones(26), future)
    assert np.allclose(z[:, -1], 3)
    assert np.allclose(z[6:, 1:5], 10)


def test_tidal_reconstruction_is_bounded():
    origin = 20*trial.DAY
    ts = np.arange(origin-9*trial.DAY, origin, 3600)
    y = 4 + np.sin((ts-origin)*2*np.pi/(12.4206012*3600))
    future = origin + np.arange(6, 337)*3600
    z = trial.corrections(ts, y, origin, origin, np.full(26, 5.), future)
    assert np.allclose(z[:, -1], z[:, 2])
    assert np.all(z[:, 2:5] >= y.min()-1e-12) and np.all(z[:, 2:5] <= y.max()+1e-12)
