"""Keep sensor availability separate from official scores."""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from tools.validation.china_camp_depth_20261231 import depth as d  # noqa: E402


def test_direction_requires_previous_depth():
    sample = d.score.Sample(100, 1, 3000, 3000, 1.5, 12)
    rows = {3000: (2, 12, 12)}
    assert d.match(rows, sample, sample) == ("unknown", 2)
    for value, name in [(1, "rising"), (2, "flat"), (3, "falling"), (0, "unknown")]:
        rows[1200] = (value, 11, 10)
        assert d.match(rows, sample, sample) == (name, 2)


def test_no_reclassification_of_mismatched_data():
    sample = d.score.Sample(100, 1, 3000, 3000, 1.5, 12)
    assert d.match({}, sample, sample)[0] == "missing"
    assert d.match({3000: (2, 13, 12)}, sample, sample)[0] == "revised"
    assert d.match({3000: (0, 12, 12)}, sample, sample)[0] == "nonpositive"
    rows = [(sample, sample, "nonpositive", 0, "miss"), (sample, sample, "unknown", 2, "miss")]
    result = d.report(rows, 1, 2)
    assert result["all"]["misses"] == 2
    assert result["positive"]["misses"] == 1
