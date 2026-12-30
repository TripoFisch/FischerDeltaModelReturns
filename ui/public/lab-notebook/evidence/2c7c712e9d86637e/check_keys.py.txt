import pytest
from protect_keys import unique
from visit_spread import SINGLE


def row(activity, result, method="Other"):
    return {
        "Activity_ActivityIdentifier": activity,
        "Result_MeasureIdentifier": result,
        "SampleCollectionMethod_Name": method,
        "Activity_StartDate": "2025-10-05",
    }


def test_conflict_separate():
    series = [row("a", "A"), row("a", "B"), row("b", "C", SINGLE)]
    chosen, errors = unique(series)
    assert chosen == series[2:]
    assert errors["Activity_ActivityIdentifier"]["conflicting_records"] == 2


@pytest.mark.parametrize(
    "bad", [row("a", "B", SINGLE), row("b", "A", SINGLE), row("", "D", SINGLE)]
)
def test_conflict_involving_target(bad):
    with pytest.raises(ValueError, match="Ambiguous target"):
        unique([row("a", "A"), bad])
