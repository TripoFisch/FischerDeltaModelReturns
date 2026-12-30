from timely import alignment, local_bounds


def test_month():
    a, b = local_bounds("2026-11")
    assert b - a == 721 * 3600
    a, b = local_bounds("2026-12")
    assert b - a == 744 * 3600


def test_missing_and_turnouts():
    key = "2026-09"
    meta = {
        "source": "Sacramento River",
        "kind": "river_diversion",
        "status": "preliminary",
        "unit": "acre-ft",
        "months": {key: 0},
    }
    assert alignment({key: 720}, [meta])[key]["eligible"]
    assert not alignment({key: 720}, [{**meta, "kind": "offtake"}])[key]["eligible"]
    assert not alignment({key: 720}, [{**meta, "months": {key: None}}])[key]["eligible"]
    assert not alignment({key: 575}, [meta])[key]["eligible"]
