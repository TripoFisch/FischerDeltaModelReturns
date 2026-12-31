import pytest
from network import NOON, PEERS, Q, freeze, results, verify
from score_outlook import calculate


def test_cutoffs(monkeypatch, tmp_path):
    monkeypatch.setattr("time.time", lambda: NOON)
    with pytest.raises(ValueError, match="late"):
        freeze([], tmp_path)
    with pytest.raises(ValueError, match="mature"):
        verify([], NOON)


def test_gaps():
    assert not results([], {}, {})["checks"]["qualified"]


def test_sweep_is_separate():
    c = [{"quantity": Q, "days": range(2, 15)} for i in range(23)]
    e = {
        (Q, w, str(i), m): [
            1.0 if m == "network" else 0.0 if i == 0 and m == "DSM2" else 2.0
        ]
        for i in range(23)
        for w in ("later", "d14")
        for m in (*PEERS, "network")
    }
    _, _, p, g = calculate(e)
    r = results(c, p, g)
    assert r["checks"]["qualified"] and not r["allBeatDSM2"]["later"]
    assert not results(c[:-1], p, g)["checks"]["qualified"]
    assert any(t["percent"] is None and t["gain"] < 0 for t in r["margins"])
    g[Q, "d14", "network"]["1"]["rmse"] = 2.21
    assert not results(c, p, g)["checks"]["qualified"]
