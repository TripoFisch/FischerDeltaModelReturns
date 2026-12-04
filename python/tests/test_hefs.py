import csv
import importlib
import io
from datetime import UTC, datetime
from email.utils import formatdate
from pathlib import Path
from zipfile import ZipFile

import pytest
from fdmr_store import Value

ISSUE_ID = "2026111912"
ISSUE = int(datetime(2026, 11, 19, 12, tzinfo=UTC).timestamp())
HOUR = 3600


def modules():
    assert importlib.util.find_spec("fdmr_adapters.cnrfc_hefs"), "missing HEFS adapter"
    assert importlib.util.find_spec("fdmr_runner.ensemble"), "missing ensemble verification"
    return importlib.import_module("fdmr_adapters.cnrfc_hefs"), importlib.import_module("fdmr_runner.ensemble")


def archive_bytes(group="UpperSacramento", issue=ISSUE_ID, offset=0, tail=3, members=44, missing=False,
                  second_members=None):
    second_members = members if second_members is None else second_members
    nominal = int(datetime.strptime(issue, "%Y%m%d%H").replace(tzinfo=UTC).timestamp())
    raw = io.StringIO()
    wr = csv.writer(raw)
    wr.writerow(["GMT", *(["BDBC1"] * members), *(["VONC1"] * second_members), "NOT_FLOW"])
    wr.writerow(["", *(["QINE"] * (members + second_members)), "SSTG"])
    for h in range(tail + 1):
        stamp = datetime.fromtimestamp(nominal + h * HOUR, UTC).strftime("%Y-%m-%d %H:%M:%S")
        first = [offset + i + h for i in range(members)]
        if missing and h == 1:
            first[1] = -9999
        wr.writerow([stamp, *first, *(100 + i + h for i in range(second_members)), 900])
    output = io.BytesIO()
    with ZipFile(output, "w") as z:
        z.writestr(f"{issue}_{group}_hefs_csv_hourly.csv", raw.getvalue())
    return output.getvalue()


@pytest.mark.parametrize("count", [43, 44, 45])
def test_parser_preserves_native_trace_positions_across_roster_rollovers(count):
    adapter, _ = modules()
    parsed = adapter.parse(archive_bytes(members=count, missing=True), "UpperSacramento", ISSUE_ID, ["BDBC1", "VONC1"])

    assert parsed.members == tuple(range(count))
    assert parsed.member_identity["kind"] == "source-column-position"
    assert parsed.member_identity["historical_years"] is None
    assert parsed.member_identity["historical_year_status"] == "unresolved_source_conflict"
    assert all(e["sha256"] and e["retrieved_at"] for e in parsed.member_identity["evidence"])
    assert parsed.targets == tuple(ISSUE + h * HOUR for h in range(4))
    assert parsed.flows["BDBC1"][0][0] == 0
    assert parsed.flows["BDBC1"][1][1] is None
    assert parsed.flows["BDBC1"][1][2] == pytest.approx(84.950539776)
    assert parsed.flows["VONC1"][0][-1] == pytest.approx((99 + count) * 28.316846592)


def test_parser_refuses_a_truncated_roster_or_wrong_archive_identity():
    adapter, _ = modules()
    with pytest.raises(ValueError, match="inconsistent.*roster"):
        adapter.parse(archive_bytes(members=43, second_members=44), "UpperSacramento", ISSUE_ID, ["BDBC1"])
    with pytest.raises(ValueError, match="archive identity"):
        adapter.parse(archive_bytes(group="LowerSacramento"), "UpperSacramento", ISSUE_ID, ["BDBC1"])
    with pytest.raises(ValueError, match="QINE"):
        adapter.parse(archive_bytes(), "UpperSacramento", ISSUE_ID, ["NOT_FLOW"])


@pytest.mark.parametrize("issue,water_year,status", [
    ("2026093012", 2026, "not_encoded_in_csv"),
    ("2026100112", 2027, "unresolved_source_conflict"),
    ("2027093012", 2027, "unresolved_source_conflict"),
    ("2027100112", 2028, "not_encoded_in_csv"),
])
def test_historical_year_conflict_is_scoped_to_documented_water_year(issue, water_year, status):
    adapter, _ = modules()
    parsed = adapter.parse(archive_bytes(issue=issue, members=1), "UpperSacramento", issue, ["BDBC1"])
    assert parsed.members == (0,)  # Single-column products remain inspectable.
    assert parsed.member_identity["historical_years"] is None
    assert parsed.member_identity["archive_water_year"] == water_year
    assert parsed.member_identity["historical_year_status"] == status


def test_same_issue_revisions_keep_raw_bytes_and_first_receipt(tmp_path):
    adapter, _ = modules()
    original, revised = archive_bytes(), archive_bytes(offset=1)
    responses = iter([original, original, revised])
    fetched = iter([ISSUE + 5 * HOUR, ISSUE + 6 * HOUR, ISSUE + 7 * HOUR])

    def get(url, *, reply_headers):
        assert url.endswith("2026111912_UpperSacramento_hefs_csv_hourly.zip")
        reply_headers["last-modified"] = formatdate(ISSUE + 4 * HOUR, usegmt=True)
        return next(responses)

    first, repeat, change = [
        adapter.fetch(tmp_path, "UpperSacramento", ISSUE_ID, ["BDBC1"], get=get, clock=lambda: next(fetched))
        for _ in range(3)
    ]
    assert first.directory == repeat.directory != change.directory
    assert first.receipt.received_at == repeat.receipt.received_at == ISSUE + 5 * HOUR
    assert first.receipt.source_modified_at == ISSUE + 4 * HOUR
    assert change.receipt.received_at == ISSUE + 7 * HOUR
    assert (first.directory / "source.zip").read_bytes() == original
    assert (change.directory / "source.zip").read_bytes() == revised
    assert adapter.load(first.directory, ["BDBC1"]) == first


def test_reloading_archive_verifies_raw_bytes_against_receipt(tmp_path):
    adapter, _ = modules()
    saved = adapter.fetch(tmp_path, "UpperSacramento", ISSUE_ID, ["BDBC1"],
                          get=lambda _url, **_kwargs: archive_bytes(), clock=lambda: ISSUE + HOUR)
    (saved.directory / "source.zip").write_bytes(archive_bytes(offset=2))
    with pytest.raises(ValueError, match="digest"):
        adapter.load(saved.directory, ["BDBC1"])


def test_trajectory_export_does_not_mislabel_positions_as_years(tmp_path):
    pytest.importorskip("fdmr_py")
    import numpy as np

    _, ensemble = modules()
    path = Path(__file__).resolve().parents[2] / "tools/validation/hefs_sacramento/run.py"
    spec = importlib.util.spec_from_file_location("hefs_replay", path)
    replay = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(replay)
    output = tmp_path / "traces.npz"
    series = ensemble.Series(ISSUE, ISSUE, (0, 1), {ISSUE + HOUR: (25.0, 50.0)})
    replay._write_trajectories(output, (0, 1), {"raw": {"gauge": series}})
    with np.load(output) as data:
        assert "member_years" not in data.files
        assert data["member_ids"].tolist() == [0, 1]
        assert data["raw_gauge_discharge_m3s"].tolist() == [[25.0, 50.0]]


def test_scores_empirical_crps_central_interval_and_thresholds():
    _, ensemble = modules()
    result = ensemble.scores([0, 2], 1, [1, 2])
    assert result["crps"] == pytest.approx(0.5)
    assert result["interval_80_hit"] == 1
    assert result["interval_80_width"] == pytest.approx(1.6)
    assert result["brier"] == {1: pytest.approx(0.25), 2: pytest.approx(0.25)}
    assert ensemble.scores([2], 1, [1])["crps"] == pytest.approx(1)


def test_matched_scores_require_both_publications_and_their_shared_member_support():
    _, ensemble = modules()
    first = ISSUE + 2 * HOUR
    publication = ISSUE + HOUR
    later = ISSUE + 3 * HOUR
    shared = ISSUE + 5 * HOUR
    missing = ISSUE + 6 * HOUR
    raw = ensemble.Series(ISSUE, publication, (1980, 1981), {
        first: (1, 2), later: (1, 2), shared: (3, 5), missing: (3, 5),
    })
    routed = ensemble.Series(ISSUE, later - 1000, (1980, 1981), {
        first: (0, 0), later: (1, 1), shared: (4, 4), missing: (3, None),
    })
    observed = [Value(ISSUE, 2), Value(first, 2), Value(later - 1050, 2),
                Value(shared + 10, 4), Value(missing, 4)]

    got = ensemble.matched_scores({"raw": raw, "routed": routed}, observed, ISSUE + 6 * HOUR, [4])
    assert got["support"]["pairs"] == 1
    assert got["support"]["nominal_lead_hours"] == [5, 5]
    assert got["support"]["members"] == 2
    assert got["exclusions"]["target_at_or_before_availability"] == 1
    assert got["exclusions"]["observation_at_or_before_availability"] == 1
    assert got["exclusions"]["incomplete_members"] == 1
    assert got["metrics"]["raw"]["crps"] == pytest.approx(0.5)
    assert got["metrics"]["routed"]["crps"] == 0
    assert got["metrics"]["persistence"]["crps"] == 2


def test_coherent_routing_horizon_stops_at_first_missing_member():
    _, ensemble = modules()
    start, second, third, fourth = (ISSUE + h * HOUR for h in range(4))
    left = ensemble.Series(start, start, (1980, 1981), {t: (1, 2) for t in (start, second, third, fourth)})
    right = ensemble.Series(start, start, (1980, 1981), {start: (2, 1), second: (2, 1), third: (2, None)})

    assert ensemble.coherent_targets([left, right], fourth) == (start, second)
    with pytest.raises(ValueError, match="issue"):
        ensemble.coherent_targets([left, ensemble.Series(start + HOUR, start + HOUR, (1980, 1981), {})], fourth)
    with pytest.raises(ValueError, match="member"):
        ensemble.coherent_targets([left, ensemble.Series(start, start, (0, 1), {})], fourth)


def test_weather_manifest_requires_documented_linkage_for_joint_members():
    _, ensemble = modules()
    members = (1980, 1981)
    fixed = ensemble.weather_manifest(members, {"mode": "deterministic", "reference": "held weather"})
    assert fixed["mode"] == "deterministic"
    with pytest.raises(ValueError, match="linkage"):
        ensemble.weather_manifest(members, {"mode": "joint", "reference": "GEFS",
                                            "member_links": {1980: "p1", 1981: "p2"}})
    with pytest.raises(ValueError, match="member"):
        ensemble.weather_manifest(members, {"mode": "deterministic", "reference": "held weather",
                                            "member_links": {1980: "p1"}})


def test_routing_uses_the_same_trace_at_both_gauges_and_rejects_future_measurements():
    pytest.importorskip("fdmr_py")
    from fdmr_plugins.river_routing.channel import ChannelShape

    _, ensemble = modules()
    times = [ISSUE + h * HOUR for h in range(5)]
    shape = ChannelShape(30, 0, 10, 0, 1, 1, 12)
    src = ensemble.Series(ISSUE, ISSUE, (1980, 1981), {t: (20, 40) for t in times})
    known = [Value(ISSUE - HOUR, 10), Value(ISSUE, 10)]

    def run(observed):
        gauges = [ensemble.RiverGauge(0, shape, observed, src), ensemble.RiverGauge(3000, shape, observed, src)]
        return ensemble.route_river(3000, gauges, {"upstream": 500}, times[-1], warmup=HOUR)["upstream"]

    result = run(known + [Value(ISSUE + HOUR, 9999)])
    assert result == run(known)
    assert result.values[times[2]] == pytest.approx((20, 40))
    assert times[-1] not in result.values  # downstream interpolation still needs forcing beyond this cell's last target


@pytest.mark.parametrize("anchored", [False, True], ids=["held_release", "anchored_forecast"])
def test_routing_initializes_from_latest_off_grid_reading(anchored):
    pytest.importorskip("fdmr_py")
    from fdmr_plugins.river_routing.channel import ChannelShape

    _, ensemble = modules()
    times = [ISSUE + h * HOUR for h in range(5)]
    shape = ChannelShape(30, 0, 10, 0, 1, 1, 12)
    src = ensemble.Series(ISSUE, ISSUE, (1980, 1981), {t: (20, 40) for t in times})

    def run(last_reading):
        release_obs = [Value(ISSUE - 900, 10), last_reading, Value(ISSUE + 1, 9999)]
        gauges = [
            ensemble.RiverGauge(500, shape, release_obs, src if anchored else None),
            ensemble.RiverGauge(3000, shape, [Value(ISSUE, 25)], src),
        ]
        return ensemble.route_river(3000, gauges, {"release": 500}, times[-1], anchored=anchored,
                                    warmup=HOUR)["release"].values[times[2]]

    actual = run(Value(ISSUE - 1, 100))
    assert actual == pytest.approx(run(Value(ISSUE, 100)))
    assert all(80 <= flow <= 100 for flow in actual)
