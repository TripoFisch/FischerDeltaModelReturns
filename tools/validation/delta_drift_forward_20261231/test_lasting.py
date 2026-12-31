import pytest
from lock_lasting import NOON, STOP, prepare
from score_lasting import tests as evaluate_gates
from score_outlook import calculate


def test_late_freeze(monkeypatch, tmp_path):
    monkeypatch.setattr("time.time", lambda: NOON)
    with pytest.raises(ValueError, match="window"):
        prepare(tmp_path, tmp_path, tmp_path, tmp_path)


def test_gate_and_incomplete_controls():
    q = "specific_conductance"
    active = [
        {"quantity": q, "gauge": str(i), "days": list(range(2, 15))} for i in range(23)
    ]
    errors = {
        (q, w, s["gauge"], m): [1.0 if m in ("lasting", "joint") else 2.0]
        for s in active
        for w in ("exact", "later", "d14")
        for m in ("lasting", "joint", "combined", "issued", "DSM2", "hold")
    }
    _, _, network, detail = calculate(errors)
    assert evaluate_gates(STOP, active, network, detail)["qualifies"]
    assert not evaluate_gates(STOP - 1, active, network, detail)["qualifies"]
    assert not evaluate_gates(STOP, active[:-1], network, detail)["qualifies"]
    detail[q, "exact", "lasting"].pop("3")
    assert not evaluate_gates(STOP, active, network, detail)["qualifies"]
