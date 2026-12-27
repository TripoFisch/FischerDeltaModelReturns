"""Behavioral tests for dated NOAA interviews and the clock-free seasonal diagnostic."""
import json
from pathlib import Path

import pytest

HERE = Path(__file__).resolve().parents[2] / "tools/validation/hudson_bass_20261227"


@pytest.fixture
def survey(monkeypatch):
    monkeypatch.syspath_prepend(str(HERE))
    import interviews
    import bass_season

    return interviews, bass_season


def interview():
    return dict(ID_CODE="0000020230420001", YEAR="2023", MONTH="04", WAVE="2", TIME="1130", ST="36",
                AREA_X="5", KOD="wd", MODE_F="8", GEAR="1", PRIM1="8835020102", TSN1="167680",
                PRIM1_COMMON="STRIPED BASS", HRSF="2.5", BOAT_HRS="4.0", LEADER="0000020230420001",
                CATCH="2", F_BY_P="8", SEP_FISH="8", CNTRBTRS="1")


def test_date_duration_individual_and_taxon(survey):
    src, _ = survey
    t = interview()
    assert str(src.interview_day(t)) == "2023-04-20"
    assert src.reason(t, True) is None
    assert src.reason(t, False) == "other_mode_or_gear"
    for field, bad in (("IMP_REC", "1"), ("MONTH", "05"), ("WAVE", "1"), ("ID_CODE", "bad"),
                       ("HRSF", "0"), ("TIME", "0330"), ("BOAT_HRS", "2.0"), ("HRS_DTD", "99.9"),
                       ("ST", "24"), ("CNTRBTRS", "2"), ("CATCH", "3"), ("TSN1", "1")):
        assert src.reason(t | {field: bad}, True)
    shore = t | dict(MODE_F="5")
    assert src.reason(shore | dict(ADD_HRS="0.00"), False) is None
    assert src.reason(shore | dict(ADD_HRS="2.00"), False)
    with pytest.raises(AssertionError):
        src.archive(2026)


def test_no_fish_missing_record_and_released_fish(survey):
    src, _ = survey
    t = interview()
    zero = t | dict(SP_CODE="", COMMON="", TOT_CAT="0", CLAIM_UNADJ="0", HARVEST_UNADJ="0", RELEASE_UNADJ="0")
    assert src.tally(t, []) == "no_detail"
    assert src.tally(t, [zero])["no_fish"] == 1
    release = zero | dict(SP_CODE=src.CODE, COMMON=src.NAME, TOT_CAT="2", RELEASE_UNADJ="2")
    assert src.tally(t, [release])["positive"] == 1
    assert src.tally(t, [release])["kept_trips"] == 0
    assert src.tally(t, [release, release]) == "duplicate_species"
    assert src.tally(t, [release | dict(TOT_CAT="1.5")]) == "adjusted_or_partial"
    assert src.tally(t, [release | dict(COMMON="OTHER")]) == "taxon_uncertain"
    assert src.tally(t, [release | dict(CLAIM_UNADJ="1", TOT_CAT="3")]) == "catch_conflict"


def test_no_future_outcomes_in_scaling(survey):
    _, model = survey
    past = [(2019, 4, {"trips": 4, "positive": 1})]
    fit = model.fit(past, model.calendar())
    assert fit[4]["season"] == pytest.approx(0.25)
    assert fit[12]["monthly"] == 0.25
    with pytest.raises(AssertionError):
        model.fit(past + [(2021, 5, past[0][2])], model.calendar())
    assert model.brier(4, 1, 0.25) == 0.1875


def test_saved_monthly_reductions(survey):
    src, model = survey
    for prefix in ("initial-", "", "boat-"):
        file = (HERE / (prefix + "monthly.json")).read_bytes()
        assert not any(k in file for k in (b"ID_CODE", b"LEADER", b"INTSITE"))
        out = src.check(json.loads(file)["years"], prefix == "boat-")
        assert out == json.loads((HERE / (prefix + "support.json")).read_bytes())
        assert out["development"]["qualified"] == (prefix == "boat-")
    final = model.calculate()
    assert final == json.loads((HERE / "season.json").read_bytes())
    assert final["score"]["total"]["positive"] == 438
    assert not any(r["passed"] for r in final["decision"].values())
