from inlet_receipt import clock, first_slot, opportunity, sealed


def test_tied_receipts_are_atomic():
    r = {0: 1080, 900: 1080}
    assert opportunity(r, 0, 3600)["exposure_s"] == 0
    assert max(sealed(r, 1080)) == 900
    assert not sealed(r, 1079)


def test_revision_later_than_successor():
    r = {0: 2200, 900: 1800}
    assert opportunity(r, 0, 3600)["exposure_s"] == 0
    assert max(sealed(r, 2200)) == 900


def test_grid_end_exclusive():
    r = {3600: 3600, 4500: 5400}
    z = opportunity(r, 3600, 10800)
    assert z["exposure_s"] == 1800 and z["quarter"]["intervals"] == 2
    assert z["hour"]["intervals"] == 1
    assert first_slot(4501, 900) == 5400


def test_information_clocks_and_stale():
    rows = {900: (5.0, None, 100), 1800: (6.0, None, 2000)}
    assert clock(rows) == {900: 900, 1800: 2000}
    assert clock(rows, 15) == {900: 1800, 1800: 2700}
    assert sealed(clock(rows), 900, 900) == []


def test_moving_issue_checks_only_remaining_hold():
    from inlet_receipt import BEGIN, reference

    rows = {
        BEGIN: (5.0, None, BEGIN),
        BEGIN + 900: (8.0, None, BEGIN + 950),
        BEGIN + 1800: (9.0, None, BEGIN + 1800),
    }
    assert reference(rows, clock(rows), BEGIN + 949) == (BEGIN, 5.0)
    assert reference(rows, clock(rows), BEGIN + 950) == (BEGIN + 900, 8.0)
