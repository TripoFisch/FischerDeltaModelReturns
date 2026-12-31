"""A provider issue clock and a local receipt time answer different questions."""

import io
import zipfile

import pytest
from fdmr_adapters import cnrfc
from fdmr_store import Store, Value

STAMP = "2026112418"
EARLY = "2026112412"
SPEC = {"group": "G", "point": "A"}
NOW = cnrfc.issue_time(STAMP)


def feed(stamp=STAMP, value=1):
    data = io.BytesIO()
    with zipfile.ZipFile(data, "w") as f:
        f.writestr(
            stamp + "_G.csv", "time,A\nUTC,QINE\n2026-11-24 18:00," + str(value) + "\n"
        )
    return data.getvalue()


def get(raw):
    return lambda url: (
        (STAMP + "_G_csv_export.zip").encode() if url == cnrfc.INDEX else raw
    )


def forecast(db, asof, strict=False):
    return cnrfc.river_forecast(
        db, SPEC, "A", asof, NOW + 3600, True, require_receipt=strict
    )


def test_wrong_label_rejected_before_writing(tmp_path):
    archive = tmp_path / "cnrfc-issues"
    db = Store(str(tmp_path / "fdmr.sqlite"))
    with pytest.raises(ValueError, match="advertised"):
        cnrfc.CnrfcAdapter(db, get(feed(EARLY)), archive).fetch("G", ["A"])
    assert db.latest("cnrfc", "A", "discharge") is None
    assert not archive.exists()


def test_mislabeled_old_bytes_cannot_advance_a_replay(tmp_path):
    db = Store(str(tmp_path / "fdmr.sqlite"))
    d = tmp_path / "cnrfc-issues" / "G"
    d.mkdir(parents=True)
    (d / (EARLY + ".zip")).write_bytes(feed())
    assert forecast(db, NOW - 1) is None and forecast(db, NOW) is None
    (d / (EARLY + ".zip")).write_bytes(feed(EARLY))
    (d / (STAMP + ".zip")).write_bytes(feed("2026112500", 2))
    assert forecast(db, NOW) == [(NOW, cnrfc.KCFS)]
    assert forecast(db, NOW, True) is None


def test_late_receipt_and_archive_integrity(tmp_path, monkeypatch):
    db = Store(str(tmp_path / "fdmr.sqlite"))
    archive = tmp_path / "cnrfc-issues"
    monkeypatch.setattr(cnrfc.time, "time", lambda: NOW + 300)
    data = feed()
    assert cnrfc.CnrfcAdapter(db, get(data), archive).fetch("G", ["A"]) == (STAMP, 1)
    file = archive / "G" / (STAMP + ".zip")
    assert file.read_bytes() == data
    assert forecast(db, NOW) is None and forecast(db, NOW + 299, True) is None
    assert forecast(db, NOW + 300, True) == [(NOW, cnrfc.KCFS)]
    assert cnrfc.live_series(db, "A", NOW, NOW + 1)
    assert not cnrfc.live_series(db, "A", NOW, NOW + 1, available_by=NOW + 299)
    assert cnrfc.live_series(db, "A", NOW, NOW + 1, available_by=NOW + 300)
    cnrfc._preserve(file, data, NOW + 600)
    assert forecast(db, NOW + 300, True) == [(NOW, cnrfc.KCFS)]
    file.write_bytes(feed(value=3))
    assert forecast(db, NOW + 900) is None
    file.write_bytes(data)
    file.with_suffix(".receipt.json").write_text("{")
    assert forecast(db, NOW + 900) is None


def test_live_history_with_overwrites_or_no_tag(monkeypatch):
    db = Store()
    monkeypatch.setattr(cnrfc.time, "time", lambda: NOW)
    db.put_values("cnrfc", "A", "discharge", "m3/s", [Value(NOW, 1)])
    assert cnrfc.live_series(db, "A", NOW, NOW + 1)
    assert not cnrfc.live_series(db, "A", NOW, NOW + 1, available_by=NOW)
    db.put_values(
        "cnrfc",
        "A",
        "discharge",
        "m3/s",
        [Value(NOW, 2, EARLY), Value(NOW + 3600, 3, EARLY)],
    )
    monkeypatch.setattr(cnrfc.time, "time", lambda: NOW + 300)
    db.put_values("cnrfc", "A", "discharge", "m3/s", [Value(NOW, 5, STAMP)])
    # Never infer that an overwritten hour was available before its revision.
    assert cnrfc.live_series(db, "A", NOW, NOW + 7200, available_by=NOW) == [
        Value(NOW + 3600, 3, EARLY)
    ]
    assert cnrfc.live_series(db, "A", NOW, NOW + 7200, available_by=NOW + 300) == [
        Value(NOW, 5, STAMP)
    ]


def test_expiry_keeps_archive_and_receipt_together(tmp_path, monkeypatch):
    archive = tmp_path / "cnrfc-issues"
    db = Store(str(tmp_path / "fdmr.sqlite"))
    d = archive / "G"
    old = d / "2026112018.zip"
    cnrfc._preserve(old, feed("2026112018"), NOW - 4 * 86400)
    monkeypatch.setattr(cnrfc.time, "time", lambda: NOW)
    cnrfc.CnrfcAdapter(db, get(feed()), archive, keep_days=1).fetch("G", ["A"])
    assert not old.exists() and not old.with_suffix(".receipt.json").exists()
    assert forecast(db, NOW, True) == [(NOW, cnrfc.KCFS)]


def test_interrupted_receipt_write_is_not_treated_as_a_valid_pair(
    tmp_path, monkeypatch
):
    archive = tmp_path / "cnrfc-issues"
    db = Store(str(tmp_path / "fdmr.sqlite"))
    z = archive / "G" / (STAMP + ".zip")
    cnrfc._preserve(z, feed(), NOW)
    replace = cnrfc._replace

    def broken(path, data):
        if path == z:
            raise OSError("stopped")
        return replace(path, data)

    monkeypatch.setattr(cnrfc, "_replace", broken)
    with pytest.raises(OSError, match="stopped"):
        cnrfc._preserve(z, feed(value=10), NOW + 60)
    assert forecast(db, NOW + 100) is None
