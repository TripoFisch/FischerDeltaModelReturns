"""Prove that supplemental predictions cannot create their own issue history."""
import base64
import hashlib
import json
import sqlite3
import zlib

import pytest

from fdmr_runner import issued_hours as hours


def sample():
    index = dict(now="2026-12-31T01:15Z", publication_token="token")
    issue = hours.ledger.stamp(index["now"])
    db = sqlite3.connect(":memory:")
    db.executescript("""
        CREATE TABLE cycles(cycle, kind, made);
        CREATE TABLE predictions(cycle, kind, point, t);
        CREATE TABLE publication_receipts(cycle, kind, published);
    """)
    body = dict(issue=issue, token="token", format=1, step=3600, rows={})
    for kind in hours.KINDS:
        db.execute("INSERT INTO cycles VALUES (?,?,?)",
                   (issue, kind, zlib.compress(hours.encode(index)).hex()))
        db.execute("INSERT INTO predictions VALUES (?,?,?,?)", (issue, kind, 1, issue))
        db.execute("INSERT INTO publication_receipts VALUES (?,?,?)", (issue, kind, issue+3600))
        body["rows"][kind] = [[1, [[49, 2.0, None], [50, 3.0, 2.9]]]]
    raw = zlib.compress(hours.encode(body))
    packet = dict(payload=base64.b64encode(raw).decode(), sha256=hashlib.sha256(raw).hexdigest())
    return db, index, packet


def test_idempotence_and_collision(tmp_path):
    db, index, packet = sample()
    path = hours.retain(tmp_path, db, index, packet)
    assert path == hours.retain(tmp_path, db, index, packet)
    data, published = hours.confirmed(json.loads(path.read_bytes()), db, index)
    assert published == data["issue"] + 3600 and data["rows"]["live:ours"][0][1][1][2] == 2.9
    path.write_bytes(b"prior record")
    with pytest.raises(ValueError, match="collision"):
        hours.retain(tmp_path, db, index, packet)
    assert path.read_bytes() == b"prior record" and list(tmp_path.iterdir()) == [path]
    db.close()


@pytest.mark.parametrize("sql", [
    "DELETE FROM publication_receipts WHERE kind='live:ours'",
    "UPDATE cycles SET made=NULL WHERE kind='live'",
    "UPDATE predictions SET point=6",
    "UPDATE publication_receipts SET published=100 WHERE kind='live:ours'",
])
def test_ineligible_payload_is_never_stored(tmp_path, sql):
    db, index, packet = sample()
    db.execute(sql)
    with pytest.raises(ValueError):
        hours.retain(tmp_path, db, index, packet)
    assert not list(tmp_path.iterdir())
    db.close()
