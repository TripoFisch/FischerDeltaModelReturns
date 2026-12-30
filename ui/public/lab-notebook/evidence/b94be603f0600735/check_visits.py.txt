import pytest
from visit_spread import Reading, collect, compare, exclude, repeat, summary


def day(n):
    return [Reading(0.0, 2.0, 3.0, 1), Reading(60 * n, 6.0, 6.0, 1)]


def test_entire_bundle():
    near = summary(day(15))
    assert (
        near["median_mg_L"] == 4
        and near["mad_mg_L"] == 2
        and near["range_over_median"] == 1
    )
    long = summary(day(15) + [Reading(1200.0, 25.0, 3.0, 1)])
    counts = repeat({"one": near, "two": long, "three": summary(day(0)[:1])}, 15)
    assert (
        counts["n_dates"] == 1
        and counts["multiple_depths_recorded"] == 1
        and counts["n_analyses"] == 2
    )


def test_gate_and_sign():
    a = {f"{2025 + i // 9}-{i + 1:02d}-01": summary(day(10)) for i in range(10)}
    b = {d: summary([Reading(20 * 60.0, 1.0, None, None)]) for d in a}
    assert compare(a, b, 15)["directional"]
    assert not compare(a, b, 14)["directional"]
    b.pop(max(b))
    assert compare(a, b, None)["positive"] == 9
    assert not compare(a, b, None)["directional"]


def test_censor_and_duplicate():
    raw = {
        "Activity_TypeCode": "Sample-Routine",
        "Activity_Media": "Water",
        "Result_SampleFraction": "Unfiltered",
        "Result_MeasureUnit": "mg/L",
        "Result_MeasureStatusIdentifier": "Provisional",
        "Result_ResultDetectionCondition": "",
        "Result_MeasureQualifierCode": "",
        "DetectionLimit_TypeB": "Lower Reporting Limit",
        "DetectionLimit_MeasureUnitB": "mg/L",
        "DetectionLimit_MeasureB": "1",
        "Result_Measure": "1",
        "Result_MeasureIdentifier": "a",
    }
    assert exclude(raw) is None
    assert exclude({**raw, "Result_Measure": "0.9"}) == "outside"
    assert exclude({**raw, "Result_ResultDetectionCondition": "Below"}) == "flag"
    assert exclude({**raw, "Result_Measure": "nan"}) == "outside"
    with pytest.raises(ValueError):
        collect([raw, raw])
