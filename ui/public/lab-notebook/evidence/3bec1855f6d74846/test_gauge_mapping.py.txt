"""Small regressions from the archived outputs. No access to a live station."""

import csv
import json
import tomllib
from pathlib import Path

from fdmr_runner import delta, overlays

HERE = Path(__file__).resolve().parent
REGION = Path(overlays.__file__).resolve().parents[2] / "regions" / "sf-bay-delta"


def read(name):
    with (HERE / (name + ".csv")).open(encoding="utf8", newline="") as f:
        return list(csv.DictReader(f))


def summary():
    return json.loads((HERE / "summary.json").read_bytes())


def test_archived_grid_and_display():
    data = summary()
    assert data["grid_sizes"] == [551, 553]
    assert data["extra_ids"] == [902, 903]
    assert data["shared_fields"] == 4359
    points = read("points")
    for kind in ("live", "live:ours"):
        rows = [r for r in points if r["kind"] == kind]
        assert len(rows) == 59
        assert sum(r["overlay_reproduced"] == "1" for r in rows) == 48
        for site, slot, channel in (
            ("HOL", "104", "117"),
            ("PPT", "41", "42"),
            ("MSL", "483", "512"),
        ):
            for p in ("water_temperature", "specific_conductance"):
                assert [
                    (r["slot"], r["channel"])
                    for r in rows
                    if r["site"] == site and r["parameter"] == p
                ] == [(slot, channel)]


def test_cdec_coordinates_and_current_register():
    expected = {
        "HOL": (-121.5819, 38.0164),
        "PPT": (-121.562, 38.066),
        "MSL": (-121.8872, 38.0934),
    }
    meta = {r["site"]: r for r in read("coordinates")}
    cfg = overlays.load(REGION)
    stations = {
        r["site"]: r
        for r in cfg["stations"]
        if overlays.station_source(cfg, r) == "cdec"
    }
    assert len(meta) == 43
    assert sum(r["coordinates_match"] == "1" for r in meta.values()) == 41
    for site, xy in expected.items():
        assert (float(meta[site]["lon"]), float(meta[site]["lat"])) == xy
        assert (stations[site]["lon"], stations[site]["lat"]) == xy
    assert stations["MSL"]["model_channel"] == {"reach": "delta", "id": 512}
    assert meta["MSL"]["closest"] == "529" and float(meta["MSL"]["closest_m"]) < 1
    assert (
        meta["PPT"]["closest"] == "42" and float(meta["PPT"]["archive_line_m"]) > 1000
    )


def test_inactive_catalog_and_operated_start_are_distinct():
    dsm = tomllib.loads((REGION / "dsm2.toml").read_text(encoding="utf8"))
    old = dsm["assimilation"]
    assert old["use"] is False and summary()["assimilation_use"] is False
    assert [s["channel"] for s in old["held_out"] if s["site"] == "PPT"] == [41]
    assert [
        s["channel"] for s in dsm["shadow"]["salt_start"] if s["site"] == "PPT"
    ] == [42]
    assert {
        r["site"] for r in delta.conductance_checks(dsm, overlays.load(REGION))
    } == set(summary()["verification_only"])
    assert "PPT" not in summary()["verification_only"]
    a, b = summary()["ppt_salt_start"]
    assert a["channel"] == b["channel"] == 42
    assert a["hours"] == 25 and not a["skipped"]
    assert b["hours"] == 21 and b["skipped"]


def test_issue_and_publication_are_separate_at_the_switch():
    rows = read("switches")
    for kind in ("live", "live:ours"):
        same = [r for r in rows if r["kind"] == kind and r["site"] == "MSL"]
        ec = [r for r in same if r["parameter"] == "specific_conductance"]
        previous = max(r["issue"] for r in ec if r["slot"] == "492")
        assert previous == "2026-12-26T20:45:00Z"
        following = [r for r in same if r["issue"] > previous]
        assert following[0]["issue"] == "2026-12-26T21:15:00Z"
        assert following[0]["published"] == "2026-12-26T22:11:02Z"
        assert {r["slot"] for r in following} == {"483"}
    moved = {
        r["site"]
        for r in rows
        if r["issue"] == "2026-11-28T06:15:00Z" and r["slot"] in ("104", "492")
    }
    assert moved == {"HOL", "MSL"}


def test_keep_published_comparisons_on_their_original_slots():
    data = read("scorecard")
    assert len(data) == 30 and sum(int(r["pairs"]) for r in data) == 67679
    assert {r["starts"] for r in data} == {"24"}
    assert [
        (r["site"], r["slot"], r["current_slot"], r["pairs"])
        for r in data
        if r["slot"] != r["current_slot"]
    ] == [("MSL", "492", "483", "2243")]
