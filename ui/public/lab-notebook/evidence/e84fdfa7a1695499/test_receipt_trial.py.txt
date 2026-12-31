from contextlib import closing

from receipt_trial import ISSUE, compare, endpoint, load, memory


def test_partial_repeats_and_revisions():
    with closing(memory()) as db:
        assert load(db, [], True) == 0 and endpoint(db) is None
        load(db, [(2, None, None, 11), (1, 8., None, 11)], True)
        assert load(db, [(2, None, None, 17)], True) == 1
        assert endpoint(db) == (2, 17)
        assert load(db, [(1, 8., None, 20)], True) == 0
        assert endpoint(db) == (2, 17)
        assert db.execute("SELECT receipt FROM readings ORDER BY t").fetchall() == [(11,), (11,)]
        updates = [(2, None, "A", 21), (2, 1., "A", 22), (2, None, None, 23)]
        assert load(db, updates, True) == 4
        assert db.execute("SELECT * FROM readings WHERE t=2").fetchone() == updates[-1]
        assert endpoint(db) == (2, 23)
        assert load(db, [], True) == 0 and endpoint(db) == (2, 23)


def test_different_quality_is_a_revision():
    x = [(j, 1., None, ISSUE-1) for j in range(4)]
    y = [(0, 1., None, ISSUE+1), (2, 1., "new", ISSUE+1), (3, 4., None, ISSUE+1)]
    counts = compare(x, y)
    assert (counts["eligible"],counts["lost"],counts["revised"],counts["absent"]) == (4,1,2,1)
    assert counts["all_lost"] == 0
