"""The fish importers and the fishing rules' check against history
(tools/validation/fish_history, #183), on small made-up samples: no real
survey data is kept in the repository."""

import csv
import io
import json
import sys
import zipfile
from datetime import datetime
from pathlib import Path

import pytest

TOOL = Path(__file__).resolve().parents[2] / "tools" / "validation" / "fish_history"
sys.path.insert(0, str(TOOL))

import cvas  # noqa: E402
import fish  # noqa: E402
import rules_check  # noqa: E402
import swg21  # noqa: E402


def _write(p: Path, text: str) -> None:
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(text, encoding="latin-1")


# ---- Where a point is -------------------------------------------------------------------


def test_points_fall_in_the_estuarys_areas_and_on_river_reaches():
    places = fish.Places()
    assert places.of(-122.40, 37.82) == ("central_bay", "bay")
    assert places.of(-122.02, 38.07) == ("suisun_bay", "bay")
    assert places.of(-122.00, 38.20) == ("suisun_marsh", "delta")  # the marsh is the Delta reach's
    assert places.of(-121.75, 38.05) == ("west_delta", "delta")
    line = json.loads((fish.REGION / "american.json").read_text(encoding="utf-8"))["coords"]
    lon, lat = line[len(line) // 2]
    assert places.of(lon, lat) == ("american_river", "american")
    assert places.of(-119.0, 36.0) == ("outside", "")
    assert places.of(None, 38.0) == ("", "")


def test_outputs_never_go_inside_the_repository(tmp_path):
    with pytest.raises(SystemExit, match="inside the repository"):
        fish.out_dir(str(TOOL))
    assert fish.out_dir(str(tmp_path / "o")).is_dir()


def test_life_stage_by_length():
    assert fish.life_stage("striped_bass", 500.0) == "adult-size"
    assert fish.life_stage("striped_bass", 120.0) == "juvenile-size"
    assert fish.life_stage("striped_bass", float("nan")) == "unmeasured"


# ---- CVAS ---------------------------------------------------------------------------------

HEAD = "Section No.,Year,1,1.1,2,3\n"


def test_cvas_reads_commas_and_leaves_unsampled_and_flagged_cells_missing(tmp_path):
    d = tmp_path / cvas.FOLDER
    _write(d / "StripedBass_AnglerEffort.csv", HEAD + 'July,2009,"8,682",800,-,not open\nAugust,2009,"1,000.5",*,0,30*\n,,,,,\n')
    _write(d / "StripedBass_AnglerCatch_Harvest.csv", HEAD + "July,2009,105,63,-,-\nAugust,2009,12,0,0,-\n")
    rows = cvas.rows(tmp_path)
    got = {(r["date"], r["place"], r["measure"]): r["value"] for r in rows}
    assert got[("2009-07", "1", "angler_hours")] == 8682.0
    assert got[("2009-08", "1", "angler_hours")] == 1000.5
    assert ("2009-07", "2", "angler_hours") not in got  # '-': not sampled
    assert ("2009-07", "3", "angler_hours") not in got  # not open
    assert ("2009-08", "1.1", "angler_hours") not in got and ("2009-08", "3", "angler_hours") not in got  # flagged
    assert got[("2009-08", "2", "angler_hours")] == 0.0
    r1 = next(r for r in rows if r["place"] == "1")
    assert r1["reach"] == "bay|delta" and r1["species"] == "striped_bass" and r1["source"] == "cdfw-cvas"


def test_a_month_without_effort_has_no_catch_rate_not_a_zero():
    pd = pytest.importorskip("pandas")
    rule = {"name": "x", "kind": "target", "reaches": ["delta"], "months": list(range(1, 13))}
    rows = []
    for month, hours, caught in (("2010-01", 0.0, 0.0), ("2010-02", 100.0, 10.0), ("2010-03", 100.0, 5.0)):
        rows += [{"date": month, "place": "2", "reach": "delta", "species": "striped_bass", "measure": "angler_hours", "value": hours},
                 {"date": month, "place": "2", "reach": "delta", "species": "striped_bass", "measure": "kept", "value": caught}]
    a = rules_check.angler(pd.DataFrame(rows), rule, "striped_bass")
    by = {r["month"]: r for r in a["by_month"]}
    assert by[1]["catch_per_hour"] is None and by[2]["catch_per_hour"] == 0.1 and by[3]["catch_per_hour"] == 0.05
    assert a["catch_per_hour"]["relative"][:3] == [None, 1.0, 0.5]
    assert a["months_with_effort"] == [2, 3]


# ---- The food-web group's monthly means ---------------------------------------------------


def test_swg21_keeps_the_rules_species_and_leaves_na_out(tmp_path):
    p = tmp_path / "f.csv"
    p.write_text('"Year","Month","Region","BayStudy_MidwaterTrawl_fish_catch_per_tow_AmericanShad",'
                 '"BayStudy_OtterTrawl_fish_catch_per_tow_StripedBass_age0","BayStudy_OtterTrawl_fish_catch_per_tow_DeltaSmelt"\n'
                 '1980,2,"North",0.5,NA,3\n', encoding="utf-8")
    rows = swg21.rows(p)
    assert len(rows) == 1
    r = rows[0]
    assert (r["date"], r["species"], r["life_stage"], r["measure"], r["value"], r["reach"]) == \
        ("1980-02", "american_shad", "all ages", "catch_per_tow_midwater", 0.5, "delta")


# ---- CEDEN tissue -------------------------------------------------------------------------


def test_ceden_streams_the_zip_keeps_the_estuary_and_sums_pcbs(tmp_path):
    import ceden_tissue

    cols = ["ProjectName", "StationCode", "Latitude", "Longitude", "SampleDate", "CommonName", "TissueName", "SampleTypeCode",
            "ResultReplicate", "Analyte", "Unit", "Result", "ResQualCode", "CompositeID", "TLAvgLength(mm)"]
    rows = [
        ["2014 RMP FISH", "SB1", "38.07", "-122.02", "2014/07/01", "Striped Bass", "Fillet", "Integrated", "1", "Mercury", "ug/g ww", "0.41", "=", "C1", "520"],
        ["2014 RMP FISH", "SB1", "38.07", "-122.02", "2014/07/01", "Striped Bass", "Fillet", "Integrated", "1", "PCB 052", "ng/g ww", "2.5", "=", "C1", "520"],
        ["2014 RMP FISH", "SB1", "38.07", "-122.02", "2014/07/01", "Striped Bass", "Fillet", "Integrated", "1", "PCB 101", "ng/g ww", "NaN", "ND", "C1", "520"],
        ["Elsewhere", "X", "36.0", "-119.0", "2014/07/01", "Striped Bass", "Fillet", "Integrated", "1", "Mercury", "ug/g ww", "0.9", "=", "C2", "520"],
        ["QA", "LABQA_SWAMP", "-88", "-88", "1950/01/01", "Not Applicable", "", "CRM", "1", "Mercury", "%", "3.8", "=", "Q", ""],
        ["2014 RMP FISH", "SB1", "38.07", "-122.02", "2014/07/01", "Shiner Surfperch", "Whole", "Integrated", "1", "Mercury", "ug/g ww", "0.1", "=", "C3", ""],
    ]
    buf = io.StringIO()
    csv.writer(buf).writerows([cols, *rows])
    z = tmp_path / "tissuedata_2026-11-03.zip"
    with zipfile.ZipFile(z, "w") as f:
        f.writestr("TissueData.csv", buf.getvalue())
    out = ceden_tissue.rows(ceden_tissue.stream(z), fish.Places())
    by = {r["measure"]: r for r in out}
    assert set(by) == {"mercury", "pcbs_sum"} and len(out) == 2
    assert by["mercury"]["value"] == 0.41 and by["mercury"]["area"] == "suisun_bay" and by["mercury"]["date"] == "2014-07-01"
    assert by["pcbs_sum"]["value"] == 2.5 and by["pcbs_sum"]["congeners"] == 2  # the non-detect counts as zero
    assert by["mercury"]["life_stage"] == "adult-size"


# ---- LTMRdata and the Bay Study -----------------------------------------------------------


def test_ltmr_survey_becomes_samples_and_the_rules_species_catch(tmp_path):
    pd = pytest.importorskip("pandas")
    pytest.importorskip("pyreadr")
    import ltmr

    df = pd.DataFrame({
        "Source": "FMWT", "Station": ["405", "405", "411"], "Latitude": [38.07, 38.07, 38.05], "Longitude": [-122.02, -122.02, -121.75],
        "Date": pd.to_datetime(["2015-09-15 07:00", "2015-09-15 07:00", "2015-01-10 08:00"]),
        "Datetime": pd.to_datetime(["2015-09-15 17:30", "2015-09-15 17:30", "2015-01-10 18:00"]),
        "SampleID": ["a", "a", "b"], "Method": "Midwater trawl", "Depth": 5.0, "Sal_surf": [6.5, 6.5, 0.2], "Temp_surf": [19.0, 19.0, 9.0],
        "Tow_volume": 5000.0, "Taxa": ["Morone saxatilis", "Morone saxatilis", None], "Length": [500.0, 90.0, None],
        "Count": [1.0, 3.0, 0.0]})
    import pyreadr

    p = tmp_path / "FMWT.rda"
    pyreadr.write_rdata(str(p), df, df_name="FMWT")
    samples, catch = ltmr.survey_tables(ltmr.read(p), "FMWT", fish.Places())
    by = {s["sample_id"]: s for s in samples}
    assert set(by) == {"a", "b"}
    assert (by["a"]["area"], by["a"]["reach"], by["a"]["date"], by["a"]["time_utc"]) == ("suisun_bay", "bay", "2015-09-15", "2015-09-15T17:30Z")
    assert by["b"]["date"] == "2015-01-10" and by["b"]["reach"] == "delta" and by["a"]["salinity_psu"] == 6.5
    got = {(c["life_stage"], c["value"]) for c in catch}
    assert got == {("adult-size", 1.0), ("juvenile-size", 3.0)} and all(c["sample_id"] == "a" for c in catch)


def test_bay_study_tows_keep_bottom_water_age_classes_and_utc(tmp_path):
    openpyxl = pytest.importorskip("openpyxl")
    import baystudy

    wb = openpyxl.Workbook()
    wb.active.title = "SF Bay Study OT Metadata"
    ws = wb.create_sheet("1980-2025")
    ws.append(["Year", "Survey", "SurveyComplete", "Date", "Station", "Series", "Bay", "Depth", "SalinBott", "TempBott", "Net", "Tow",
               "Time", "TowArea", "STRBAS_Age0", "STRBAS_Age1", "STRBAS_Age2+", "STRBAS", "WHISTU", "BAYGOB"])
    ws.append([2015, 1, "A", datetime(2015, 1, 20), 433, 1, 4, 8.1, 9.5, 10.2, 2, 1, datetime(2015, 1, 20, 9, 30).time(), 2000.0,
               2, 0, 1, 3, 1, 7])
    wb.create_sheet("Fish Species Codes")
    p = tmp_path / "ot.xlsx"
    wb.save(p)
    bays = fish.areas_config()["baystudy_bays"]
    tows, catch = baystudy.tows("OT", baystudy.sheet_rows(p), fish.Places(), {}, bays)
    t = tows[0]
    assert (t["salinity_bottom_psu"], t["temperature_bottom_c"], t["salinity_psu"]) == (9.5, 10.2, None)
    assert t["time_utc"] == "2015-01-20T17:30Z" and (t["area"], t["reach"]) == ("suisun_bay", "bay")  # PST, from the bay code
    got = {(c["species"], c["life_stage"], c["value"]) for c in catch}
    assert got == {("striped_bass", "age-0", 2.0), ("striped_bass", "age-2+", 1.0), ("striped_bass", "all ages", 3.0),
                   ("white_sturgeon", "all ages", 1.0)}


# ---- The rules' check -----------------------------------------------------------------------


def test_season_is_the_forecasts_own():
    pytest.importorskip("fdmr_py")
    from fdmr_plugins.biology import fishing

    for key, rule in rules_check.rules().items():
        for m in range(1, 13):
            assert rules_check.season_of(rule, m) == fishing.season_of(rule, m), (key, m)


def _tables():
    pd = pytest.importorskip("pandas")
    samples, catch = [], []
    for i in range(480):  # every month meets every salinity ten times
        month = 1 + i % 12
        sal = [0.2, 5.0, 12.0, 20.0][(i // 12) % 4]
        sid = f"s{i}"
        samples.append({"survey": "FMWT", "sample_id": sid, "reach": "delta", "date": f"2010-{month:02d}-01",
                        "salinity_psu": str(sal), "temperature_c": "15"})
        if month in (6, 7, 8) and sal < 10:  # caught in summer, in fresh and low-salinity water
            catch.append({"sample_id": sid, "species": "striped_bass", "life_stage": "adult-size", "value": 2.0})
    return pd.DataFrame(samples), pd.DataFrame(catch)


def test_presence_by_month_says_where_it_disagrees_with_the_rule():
    samples, catch = _tables()
    rule = {"name": "x", "kind": "target", "reaches": ["delta"], "months": [1, 2, 3, 4, 5, 6]}
    p = rules_check.presence(samples, catch, rule, "striped_bass")
    a = p["fo_adult_size"]
    assert a["relative"][5:8] == [1.0, 1.0, 1.0] and a["relative"][0] == 0.0
    assert "month 7: outside the rule's months, occurrence 1.00 of the peak" in a["disagree"]
    assert "month 1: a rule month, occurrence only 0.00 of the peak" in a["disagree"]


def test_a_season_month_by_month_is_scored_by_its_factor():
    samples, catch = _tables()
    rule = {"name": "x", "kind": "target", "reaches": ["delta"], "closed_months": [1],
            "monthly_season": [0.0, 0.0, 0.0, 0.0, 0.0, 1.0, 1.0, 0.2, 0.0, 0.0, 0.0, 0.0]}
    a = rules_check.presence(samples, catch, rule, "striped_bass")["fo_adult_size"]
    assert a["rule_relative"][0] is None and a["rule_relative"][5:8] == [1.0, 1.0, 0.2]  # January closed: left out
    assert a["disagree"] == ["month 8: occurrence 1.00 of the peak, rule 0.20"]
    assert a["against_rule"]["n"] == 11


def test_salvage_is_kept_apart_and_checks_a_protected_species_months():
    pd = pytest.importorskip("pandas")
    samples = pd.DataFrame([{"survey": "Salvage", "sample_id": f"v{i}", "reach": "delta", "date": f"2010-{1 + i % 12:02d}-01"}
                            for i in range(480)])
    catch = pd.DataFrame([{"sample_id": f"v{i}", "species": "green_sturgeon", "life_stage": "unmeasured", "value": 1.0}
                          for i in range(480) if (1 + i % 12) in (1, 7)])
    rule = {"name": "x", "kind": "protected", "reaches": ["delta"], "months": list(range(2, 13))}
    sv = rules_check.salvage(samples, catch, rule, "green_sturgeon")
    assert sv["months_met"] == [1, 7] and sv["relative"][0] == 1.0 and sv["relative"][1] == 0.0
    assert sv["disagree"] == ["month 1: met at the export facilities, not a flagged month"]
    p = rules_check.presence(samples, catch, rule, "green_sturgeon")
    assert p["samples"] == 0  # salvage is not a place's catch


def test_bands_set_relative_catch_against_relative_score():
    samples, catch = _tables()
    rule = {"name": "x", "kind": "target", "reaches": ["delta"], "months": list(range(1, 13)),
            "salinity_bands": [{"below": 0.5, "score": 1.0}, {"below": 10.0, "score": 1.0}, {"below": 99.0, "score": 0.2}]}
    b = rules_check.bands(samples, catch, rule, "striped_bass", "salinity_psu", "salinity_bands", None)
    g = b["groups"]["all months"]
    assert [r["relative_catch"] for r in g["bands"]] == [1.0, 1.0, 0.0]
    assert g["against_rule"]["n"] == 3 and g["disagree"] == []  # 0 against 0.2: within 0.3


def test_restricted_sources_stay_out_of_the_published_results():
    res = {"sources": {"cdfw-cvas": {}, "ltmrdata-github": {}},
           "species": {"x": {"anglers": {"source": "cdfw-cvas"}, "presence": {"source": "ltmrdata-github"}}},
           "findings": [{"source": "cdfw-cvas", "text": "a"}, {"source": "ltmrdata-github", "text": "b"}]}
    pub = rules_check.publishable(res, set())
    assert "anglers" not in pub["species"]["x"] and "presence" in pub["species"]["x"]
    assert [f["text"] for f in pub["findings"]] == ["b"] and list(pub["sources"]) == ["ltmrdata-github"]
    assert [w["source"] for w in pub["withheld"]] == ["cdfw-cvas"]
    assert "anglers" in rules_check.publishable(res, {"cdfw-cvas"})["species"]["x"]  # once its owner agrees


def test_committed_results_hold_only_publishable_sources():
    res = json.loads((TOOL / "results.json").read_text(encoding="utf-8"))
    used = {v["source"].split(":")[0] for r in res["species"].values() for v in r.values() if isinstance(v, dict) and "source" in v}
    used |= {f["source"].split(":")[0] for f in res["findings"]} | set(res["sources"])
    assert all(fish.SOURCES[s]["publish"] for s in used), used
