from river_margin import scan


def test_omission_vs_balance():
    rows = [(i * 86400, i * 86400, 10.0, 0.0, 2.0, "early") for i in range(10)]
    rows.append((11 * 86400, 11 * 86400, 10.0, 3.0, 0.0, "late"))
    record, by = scan(rows)
    assert record["mse_gain"] > 0 and record["release_balanced"] < 0
    assert record["worst_omission"] == -9 and not record["release_resistant"]
    assert by[0]["candidate"] == 0 and by[0]["excluding"] == -9


def test_missing_release():
    record, by = scan([(0, 0, 0.0, 1.0, 1.0, "only")])
    assert record["worst_omission"] is None and not record["release_resistant"]
    assert by[0]["changed"] == 0 and by[0]["excluding"] is None


def test_narrow_shared_gain():
    rows = [(i * 86400, i * 86400, 200.0, 0.0, 2.0, str(i // 3)) for i in range(10)]
    record, _ = scan(rows)
    assert record["worst_omission"] > 0 and not record["release_resistant"]
    assert record["tie_absolute"] == 1.0
