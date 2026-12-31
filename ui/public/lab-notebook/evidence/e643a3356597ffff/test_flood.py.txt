import pytest
from lock_flood import NOON, STATIONS, prepare
from score_flood import MATURE, qualify, verify
from score_outlook import calculate


def test_must_lock_early_and_wait_for_full_maturity(tmp_path, monkeypatch):
    monkeypatch.setattr("time.time", lambda: NOON)
    with pytest.raises(ValueError, match="outside"):
        prepare(tmp_path, tmp_path, tmp_path, tmp_path, tmp_path)
    with pytest.raises(ValueError, match="incomplete"):
        verify(tmp_path, tmp_path, tmp_path, MATURE - 43200, MATURE)


def test_missing_changes_or_site_deny_success():
    q = "specific_conductance"
    coverage = [
        {"quantity": q, "gauge": "cdec/" + s, "days": range(2, 15)} for s in STATIONS
    ]
    e = {
        (q, w, r["gauge"], method): [1.0 if method == "envelope_steady" else 2.0]
        for r in coverage
        for w in ("later", "d14")
        for method in ("envelope_steady", "lasting", "issued", "DSM2", "hold")
    }
    _, _, pooled, gauges = calculate(e)
    assert qualify(coverage, pooled, gauges, True)["qualifies"]
    assert not qualify(coverage, pooled, gauges, False)["qualifies"]
    assert not qualify(coverage[:-1], pooled, gauges, True)["qualifies"]
    gauges[q, "d14", "envelope_steady"]["cdec/FPT"]["rmse"] = 2.4
    assert not qualify(coverage, pooled, gauges, True)["qualifies"]
