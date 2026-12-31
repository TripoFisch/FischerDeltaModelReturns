from pathlib import Path
import sys

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from tools.validation.forecast_evidence_20261231 import score  # noqa: E402


def sample(pub, h):
    t = pub + h * 3600
    return score.Sample(pub, score.lead(t, pub), t, t+120, 0, 100)


def test_end_uses_last_target_for_each_site_and_issue():
    group = {"x": [sample(10, 313), sample(10, 315), sample(20, 336)], "y": [sample(10, 320)]}
    assert score.last_matched_lead(group) == dict(count=3, minSeconds=315*3600, medianSeconds=320*3600,
                                                maxSeconds=336*3600)


def test_empty_or_short_series_do_not_count():
    for group in [{}, {"x": [sample(0, 312)]}, {"x": [sample(0, 337)]}]:
        with pytest.raises(ValueError):
            score.last_matched_lead(group)


def test_duplicate_waterways_do_not_duplicate_a_station_issue():
    a = score.Site("delta", "gauge", "id", "station", "salinity", "gauge")
    b = a._replace(reach="bay")
    first = score.Offer(1000, 900, (), [sample(1000, 319)])
    later = score.Offer(1100, 1000, (), [sample(1100, 334)])
    _, offers = score.unique_checks({a, b}, [(a, later), (b, first)])
    assert len(offers) == 1
    assert score.last_matched_lead({k: o.samples for k, o in offers})["maxSeconds"] == 319*3600
