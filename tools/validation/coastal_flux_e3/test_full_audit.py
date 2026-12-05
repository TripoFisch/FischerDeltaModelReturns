"""Keep absolute prescribed-water error separate from added-flux closure."""
import numpy as np
import pytest

from tools.validation.coastal_flux_e3.full_audit import continuity
from tools.validation.coastal_flux_e3.method import Correction
from tools.validation.coastal_flux_e3.test_method import rectangle


def test_absolute_continuity_is_measured_not_invented_by_added_zero_divergence():
    xy, tri, join, sea = rectangle()
    model = Correction(xy, tri, np.full(len(xy), 3.), join, sea)
    h = 2 + .1 * xy[:, 0]
    u = np.c_[.4 + .2 * xy[:, 0], -.1 * xy[:, 1]]
    slope = np.full(len(xy), .003)
    psi = model.solve(np.array([-.5, -.2, -.1]))
    result = continuity(model, h, u, slope, psi)
    # div(Hu)=H*(.2-.1)+.1*(.4+.2x), so the mean residual
    # over x=0..3 is .003+.2+.04+.03*1.5=.288m/s.
    assert result["control"]["net_volume_residual_m3_s"] == pytest.approx(.288 * 9, abs=1e-12)
    assert abs(result["control_divergence_theorem_error_m3_s"]) < 1e-12
    assert result["maximum_added_cell_flux_m3_s"] < 1e-12
    assert result["maximum_added_residual_m_s"] < 1e-12
    assert result["E3"]["net_volume_residual_m3_s"] == pytest.approx(result["control"]["net_volume_residual_m3_s"], abs=1e-12)
