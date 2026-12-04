import hashlib
import json
import math
import zlib

import numpy as np
import pytest

from fdmr_runner import baseline_archive, contest, ledger
from fdmr_store import Store, Value

HOUR = 3600
ORIGIN = 20_900 * 86400
POINT = {"reach": "river", "source": "gauges", "site": "G", "parameter": "discharge",
         "field": "flow", "element": 0, "name": "G"}


def stored(store, values, fetched):
    store.put_values("gauges", "G", "discharge", "m3/s", [Value(t, v, "P") for t, v in values])
    store._db.execute("UPDATE obs SET fetched_at=?", (fetched,))
    store._db.commit()


def test_snapshot_rejects_post_origin_times_and_post_capture_versions():
    store = Store()
    stored(store, [(ORIGIN - HOUR, 7), (ORIGIN, 8), (ORIGIN + HOUR, 999)], ORIGIN + 10)
    store._db.execute("UPDATE obs SET fetched_at=? WHERE t=?", (ORIGIN + 21, ORIGIN))
    state = baseline_archive.capture(store, POINT, {"kind": "river-routing"}, ORIGIN, ORIGIN + 20)
    assert state["persistence"] == 7
    data = zlib.decompress(bytes.fromhex(state["history_zlib_hex"]))
    assert hashlib.sha256(data).hexdigest() == state["history_sha256"]
    assert json.loads(data)["rows"] == [[ORIGIN - HOUR, 7, "P", ORIGIN + 10]]
    store.close()


def test_frozen_harmonic_and_persistence_do_not_change_after_revisions():
    store = Store()
    values = [(ORIGIN + h * HOUR, 50 + 10 * math.sin(h * 2 * math.pi / 12.4206012)) for h in range(-720, 1)]
    stored(store, values, ORIGIN)
    state = baseline_archive.capture(store, POINT, {"kind": "1d-tidal-network"}, ORIGIN, ORIGIN + 20)
    assert state["harmonic_coefficients"] is not None
    prediction = baseline_archive.predict(state, ORIGIN + 14 * 86400, ORIGIN + 30)
    stored(store, [(t, v + 500) for t, v in values], ORIGIN + 86400)
    assert baseline_archive.predict(state, ORIGIN + 14 * 86400, ORIGIN + 30) == prediction
    assert prediction[0] == 50
    assert np.isfinite(prediction).all()
    store.close()


@pytest.mark.parametrize("field,value", [
    ("persistence", float("nan")), ("persistence", {}), ("harmonic_residual", float("inf")),
    ("harmonic_frequencies_rad_s", [1, 2, 3, float("inf")]),
    ("harmonic_coefficients", [0] * 8), ("harmonic_coefficients", [0] * 8 + [True]),
    ("origin", ORIGIN + 100), ("captured_at", ORIGIN + 100),
])
def test_invalid_frozen_baselines_are_rejected(field, value):
    store = Store()
    state = baseline_archive.capture(store, POINT, {"kind": "river-routing"}, ORIGIN, ORIGIN + 20)
    store.close()
    state[field] = value
    with pytest.raises(ValueError):
        baseline_archive.predict(state, ORIGIN + HOUR, ORIGIN + 30)


def test_contest_keeps_captured_and_reconstructed_competitors_separate(tmp_path):
    store = Store(tmp_path / "store.sqlite")
    db = ledger.connect(tmp_path / "ledger.sqlite")
    stored(store, [(ORIGIN, 10), (ORIGIN + HOUR, 12)], ORIGIN + 10)
    state = baseline_archive.capture(store, POINT, {"kind": "river-routing"}, ORIGIN, ORIGIN + 20)
    db.execute("INSERT INTO points VALUES (1,'river','gauges','G','discharge','flow',0,'G',NULL)")
    for issue, recorded in [(ORIGIN, ORIGIN + 20), (ORIGIN - HOUR, ORIGIN - HOUR + 20)]:
        made = {"model_version": {"code": "same", "region": "r", "calibration": "c"},
                "reaches": [{"id": "river", "kind": "river-routing"}]}
        db.execute("INSERT INTO cycles VALUES (?,?,?,?)", (issue, "live", recorded, json.dumps(made)))
        db.execute("INSERT INTO publication_receipts VALUES (?,?,?)", (issue, "live", recorded + 10))
        db.execute("INSERT INTO predictions VALUES (?,?,?,?,?,?)", (issue, "live", 1, ORIGIN + HOUR, 14, 15))
    db.execute("INSERT INTO baseline_snapshots VALUES (?,?,?,?)", (ORIGIN, "live", 1, json.dumps(state)))
    db.commit()
    stored(store, [(ORIGIN - HOUR, 90), (ORIGIN, 100), (ORIGIN + HOUR, 12)], ORIGIN + 2 * HOUR)
    output = contest.build(tmp_path / "ledger.sqlite", tmp_path / "store.sqlite", ORIGIN + 3 * HOUR)
    groups = {g["baseline_provenance"]: g for g in output["groups"]}
    assert len(groups) == 2
    assert groups["captured_before_publication"]["comparisons"]["persistence"]["persistence"]["mae"] == 2
    assert groups["reconstructed_revised_history"]["comparisons"]["persistence"]["persistence"]["mae"] == 78
    # An empty issuance snapshot stays empty even when later backfills arrive.
    state["persistence"] = None
    db.execute("UPDATE baseline_snapshots SET state=?", (json.dumps(state),))
    db.commit()
    output = contest.build(tmp_path / "ledger.sqlite", tmp_path / "store.sqlite", ORIGIN + 3 * HOUR)
    groups = output["groups"]
    assert next(g for g in groups if g["baseline_provenance"] == "captured_before_publication")["comparisons"]["persistence"]["status"] == "no_recent_observation"
    day = output["horizon_readiness"][0]["days"][0]
    assert day["captured_snapshot_pairs"] == 1
    assert day["captured_baseline_pairs"] == 0
    state["persistence"] = {"malformed": "value"}
    db.execute("UPDATE baseline_snapshots SET state=?", (json.dumps(state),))
    db.commit()
    output = contest.build(tmp_path / "ledger.sqlite", tmp_path / "store.sqlite", ORIGIN + 3 * HOUR)
    invalid = next(g for g in output["groups"] if g["baseline_provenance"] == "invalid_snapshot")
    assert invalid["model"]["mae"] == 2
    assert invalid["comparisons"]["source"]["source"]["mae"] == 3
    assert invalid["comparisons"]["persistence"]["support"]["pairs"] == 0
    store.close()
    db.close()
