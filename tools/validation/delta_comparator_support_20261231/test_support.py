"""Synthetic eligibility exercises alongside the frozen cohort reproduction."""
from pathlib import Path
import sys

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "forecast_evidence_20261231"))
import delta  # noqa: E402


def inputs():
    return [[day, test, "delta", "agency", "g1", "discharge", "flow", 0, 2, 2, 1,
             1.2, 1.3, -1, 1, [(1796500000, 1)]]
            for day in range(1,15) for test in ("DSM2", "hold")]


def assemble(rows):
    return delta.prepare(rows, {("agency","g1"): "Inlet"}, 1798675200)


def test_removing_baseline_preserves_direct_results():
    complete, _, _ = assemble(inputs())
    result, _, _ = assemble([r for r in inputs() if r[1]=="DSM2"])
    card, salt, conductivity = result["regions"][delta.AREA]
    assert not salt["complete"] and not conductivity["complete"]
    assert card["days"][0]["hold"] is None
    assert card["days"][0]["DSM2"] == complete["regions"][delta.AREA][0]["days"][0]["DSM2"]


def test_no_pairs_means_no_wins():
    empty, days, stations = assemble([])
    assert not days and not stations
    assert len(empty["regions"][delta.AREA]) == 3
    assert all(c["unavailable"] == "no-complete-matches" and not c["sites"] and not c["days"]
               for c in empty["regions"][delta.AREA])


@pytest.mark.parametrize("rows", [inputs()[1:], inputs()+inputs()[:1]])
def test_bad_evidence_still_fails(rows):
    with pytest.raises(ValueError):
        assemble(rows)
