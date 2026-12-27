"""No runner or live station access is required for the issue audit checks."""
from pathlib import Path

import pytest


@pytest.fixture
def issue(monkeypatch):
    root = Path(__file__).resolve().parents[2] / "tools/validation/issued_water_20261227"
    monkeypatch.syspath_prepend(str(root))
    import check_issued

    return check_issued


def test_scale_finite_units_and_bounds(issue):
    def valid(values, unit="psu"):
        return issue.salt_ok("bosporus", issue.stats(values) | dict(unit=unit))

    assert valid([0.1, 17.6])
    assert not valid([0.1, 0.0176])
    assert not valid([0.1, 17.6], "kg")
    assert not valid([0.1, 39.5])
    assert not valid([float("nan"), 17.6])
    assert not valid([])


def test_missing_is_different_from_zero_and_closure(issue):
    def case(date, best, state, score):
        return dict(date=date, best_score=best, closed=state == "closed_season",
                    bite_advisory=dict(bite_state=state, bite_score=score))

    rows = [case("a", None, "habitat_unavailable", None), case("b", 0, "open", 0),
            case("c", None, "closed_season", 0), case("d", 0.9, "open", 0.7)]
    table = dict(days=list("abcd"), species={"test": dict(kind="target", days=rows)})
    report = issue.scores(table)
    assert report["counts"] == dict(missing=1, zero=1, closed=1, positive=1)
    assert report["mismatches"] == []
    rows[0]["bite_advisory"]["bite_score"] = 0
    assert len(issue.scores(table)["mismatches"]) == 1
    table["species"]["test"]["kind"] = "protected"
    assert len(issue.scores(table)["mismatches"]) == 4
