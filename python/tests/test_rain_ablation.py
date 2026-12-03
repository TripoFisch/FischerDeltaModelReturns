import importlib.util
from pathlib import Path

import pytest

PATH = Path(__file__).resolve().parents[2] / "tools/validation/virtual_gauges/rain_ablation.py"
SPEC = importlib.util.spec_from_file_location("rain_ablation", PATH)
ablation = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(ablation)

HOUR = 3600


def test_daily_distribution_conserves_depth_and_does_not_cross_day_boundary():
    mrms = [0.0] * 23 + [48.0] + [0.0] * 24
    forcing = ablation.forcing_variants([4.0, 2.0], [24.0, 48.0], mrms)
    assert forcing["stage_iv"] == [4.0, 2.0] + [1.0] * 24 + [2.0] * 24
    assert forcing["mrms_daily"] == [4.0, 2.0] + [2.0] * 24 + [0.0] * 24
    assert forcing["mrms_hourly"] == [4.0, 2.0] + mrms


def test_missing_rain_rejects_the_comparison():
    with pytest.raises(ValueError, match="missing"):
        ablation.forcing_variants([], [24.0], [0.0] * 23 + [None])


def test_scoring_uses_identical_observed_hours_and_fixed_baseline():
    flows = {"stage_iv": [2.0, 999.0, 0.0], "mrms_hourly": [1.0, 0.0, 1.0]}
    start = 100 * HOUR
    observed = {start: 3.0, start + 2 * HOUR: 3.0}
    result = ablation.paired_scores(start, 3, observed, flows, base=2.0)
    assert result["paired_hours"] == 2 and result["total_hours"] == 3
    assert result["observed_volume_m3"] == 7200.0
    assert result["variants"]["stage_iv"]["rmse_m3_s"] == 1.0
    assert result["variants"]["mrms_hourly"]["rmse_m3_s"] == 0.0
    assert result["variants"]["stage_iv"]["peak_m3_s"] == 2.0
