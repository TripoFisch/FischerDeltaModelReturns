"""Model versions side by side (#172; docs/format.md, "Model versions"): a
region's other versions published beside its default, each a whole cycle in
`versions/<id>/` that a reader opens as it opens the cycle, the default
staying at the cycle's own paths for old readers; a version that cannot be
published is left out and the default stands; a region with one version
publishes as before."""

import json
import os
import shutil
import sqlite3
import time
from pathlib import Path

import pytest

pytest.importorskip("fdmr_py")

from fdmr_runner import ledger, publish, shadow  # noqa: E402
from fdmr_runner.region import load_region  # noqa: E402


from test_publish_cycle import REGION, STEP, seeded  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
VERSIONS = """
[versions]
default = "first"

[versions.first]
name = "The first model"
about = "The region's own models."

[versions.ours]
name = "Our lake"
about = "The lake from another model."
"""


def region_with_versions(tmp_path: Path, table: str = VERSIONS) -> Path:
    rdir = tmp_path / "region"
    shutil.copytree(REGION, rdir)
    with open(rdir / "region.toml", "a", encoding="utf-8") as f:
        f.write(table)
    return rdir


def linked_reach(folder: Path, now: int, flow_source: str, value: bytes, **extra) -> Path:
    """A reach published on its own schedule, as fdmr_runner.delta publishes
    one: reach.json, its geometry and a field file."""
    (folder / "geometry").mkdir(parents=True)
    (folder / "lake").mkdir()
    geo = {"reach": "lake", "dims": 1, "network": True,
           "elements": [{"id": 1, "up": 1, "down": 2, "start_m": 0.0, "end_m": 1000.0}],
           "nodes": [{"id": 1, "lon": -100.0, "lat": 30.0}, {"id": 2, "lon": -100.01, "lat": 30.0}],
           "lines": [[[-100.0, 30.0], [-100.01, 30.0]]]}
    (folder / "geometry" / "lake.json").write_text(json.dumps(geo), encoding="utf-8")
    (folder / "lake" / "2026-11-30.fdf").write_bytes(value)
    entry = {"id": "lake", "kind": "1d-tidal-network", "dims": 1, "network": True, "elements": 1, "layers": 1,
             "fields": ["flow", "velocity"], "quality_fields": ["ec", "salinity", "depth"], "bed_fields": ["depth"],
             "time": {"start": publish.utc(now - 86_400), "step_s": STEP, "days": ["2026-11-30"]},
             "now": publish.utc(now), "certainty": [1.0], "flow_source": flow_source, **extra}
    (folder / "reach.json").write_text(json.dumps(entry), encoding="utf-8")
    return folder


@pytest.fixture
def two(tmp_path):
    """A cycle of a region with two versions: the default's lake from one
    model, the other version's from another, made from the same run."""
    now = int(time.time()) // STEP * STEP - 2 * STEP
    store = seeded(tmp_path / "store" / "fdmr.sqlite", now)
    rdir = region_with_versions(tmp_path)
    lake = linked_reach(tmp_path / "lake", now, "the first model", b"FIRST")
    ours = linked_reach(tmp_path / "ours", now, "another model", b"OURS", maths_chosen={"flow": "saint-venant-preissmann"})
    out = tmp_path / "publish"
    cdir = publish.publish(rdir, store, out, days=2, datums={}, ahead=2, extra_reaches=[lake], versions={"ours": [ours]})
    return now, out, cdir, lake, ours


def read(p: Path) -> dict:
    return json.loads(p.read_text(encoding="utf-8"))


def test_previous_station_diagnostics_never_join_public_cycles(tmp_path):
    """The last reach on disk may still follow an older publication contract."""
    now = int(time.time()) // STEP * STEP - 2 * STEP
    store = seeded(tmp_path / "store" / "fdmr.sqlite", now)
    rdir = region_with_versions(tmp_path)
    extra = dict(quality_fields=["ssc"], sediment_diagnostic="lake/sediment-pairs.json", transport_checks={"operated_quality": {
        "ssc": {"unit": "mg/L m3", "point_samples": {"unavailable": [{"site": "private-site"}]}}}})
    lake = linked_reach(tmp_path / "lake", now, "the first model", b"FIRST", **extra)
    ours = linked_reach(tmp_path / "ours", now, "another model", b"OURS", **extra)
    for src in (lake, ours):
        (src / "lake/sediment-pairs.json").write_text("diagnostic")
        (src / "shadow.json.tmp").write_text("partial")
        (src / "shadow.json").write_text(json.dumps({"ok": True, "transport": extra["transport_checks"]}))
    cycle = publish.publish(rdir, store, tmp_path / "out", days=2, datums={}, ahead=2,
                            extra_reaches=[lake], versions={"ours": [ours]})
    assert not list(cycle.rglob("sediment-pairs.json"))
    assert not list(cycle.rglob("shadow.json.tmp"))
    for folder, src in [(cycle, lake), (cycle / "versions/ours", ours)]:
        entry, = [r for r in read(folder / "index.json")["reaches"] if r["id"] == "lake"]
        assert "sediment_diagnostic" not in entry
        assert entry["quality_fields"] == ["ssc"]
        assert entry["now"] == publish.utc(now)
        assert (folder / "lake/2026-11-30.fdf").read_bytes() == (src / "lake/2026-11-30.fdf").read_bytes()
        assert entry["transport_checks"]["operated_quality"]["ssc"] == {"unit": "mg/L m3"}
        assert (src / "lake/sediment-pairs.json").read_text() == "diagnostic"
        assert "sediment_diagnostic" in read(src / "reach.json")
        assert read(folder / "shadow.json") == {"ok": True, "transport": entry["transport_checks"]}
        assert "point_samples" in read(src / "shadow.json")["transport"]["operated_quality"]["ssc"]


def test_unreadable_optional_shadow_does_not_publish_or_stop_the_reach(tmp_path):
    src = linked_reach(tmp_path / "lake", 2 * 86400, "test", b"water")
    (src / "shadow.json").write_text("not JSON")
    index = {"reaches": []}
    publish.add_reach(tmp_path / "cycle", src, index)
    assert index["reaches"][0]["id"] == "lake"
    assert not (tmp_path / "cycle/shadow.json").exists()
    assert (tmp_path / "cycle/lake/2026-11-30.fdf").read_bytes() == b"water"


def test_each_version_is_a_whole_cycle_and_the_default_stays_where_it_was(two):
    now, out, cdir, lake, ours = two
    index = read(cdir / "index.json")
    v = read(cdir / "versions" / "ours" / "index.json")
    # Old readers: the default's reaches at the cycle's own paths, unchanged.
    assert index["version"] == "first" and v["version"] == "ours"
    assert [r["id"] for r in index["reaches"]] == [r["id"] for r in v["reaches"]] == ["river", "lake"]
    assert (cdir / "lake" / "2026-11-30.fdf").read_bytes() == b"FIRST"
    assert (cdir / "versions" / "ours" / "lake" / "2026-11-30.fdf").read_bytes() == b"OURS"
    # The version's own reach from its own folder; every other file is the default's, hard-linked.
    assert os.path.samefile(cdir / "versions" / "ours" / "lake" / "2026-11-30.fdf", ours / "lake" / "2026-11-30.fdf")
    for f in (cdir / "river").iterdir():
        assert os.path.samefile(f, cdir / "versions" / "ours" / "river" / f.name)
    assert os.path.samefile(cdir / "geometry" / "river.json", cdir / "versions" / "ours" / "geometry" / "river.json")
    assert not (cdir / "versions" / "ours" / "versions").exists()
    # Its own reach says what it is, and the maths it ran.
    (vlake,) = [r for r in v["reaches"] if r["id"] == "lake"]
    (dlake,) = [r for r in index["reaches"] if r["id"] == "lake"]
    assert vlake["flow_source"] == "another model" and "maths_chosen" not in vlake
    assert vlake["maths"]["flow"]["name"] == "saint-venant-preissmann" and dlake["maths"]["flow"]["name"] == "dsm2-hydro"
    # Both indexes list both versions the same way: the default first, its path the cycle's own.
    assert index["versions"] == v["versions"]
    block = index["versions"]
    assert block["default"] == "first"
    assert [(x["id"], x["path"], x["own"]) for x in block["list"]] == [("first", "", ["lake"]), ("ours", "versions/ours/", ["lake"])]
    assert block["list"][1]["name"] == "Our lake" and block["list"][1]["about"].startswith("The lake")
    assert block["list"][1]["layers"] == {"lake": ["flow", "velocity", "ec", "salinity"]}
    assert all(x["release"] == index["release"] and x["model_version"] == index["model_version"] for x in block["list"])
    assert index["status"] == "ok" and "problems" not in v


def test_a_versions_predictions_are_kept_as_its_own_kind(two):
    _, _, cdir, _, _ = two
    db = sqlite3.connect(cdir.parents[1] / "store" / "ledger" / "test-colorado.sqlite")
    kinds = {k for (k,) in db.execute("SELECT kind FROM cycles")}
    assert kinds == {"live", "live:ours"}
    made = {k: ledger._made(m) for k, m in db.execute("SELECT kind, made FROM cycles")}
    assert made["live"]["version"] == "first" and made["live:ours"]["version"] == "ours"
    # Its own reach only: the river's points are the default's.
    reaches = {r for (r,) in db.execute(
        "SELECT DISTINCT p.reach FROM predictions x JOIN points p ON p.id = x.point WHERE x.kind = 'live:ours'")}
    assert reaches <= {"lake"}
    seen = ledger.versions_by_day(db, 0, int(time.time()) + 86_400)
    day = next(iter(seen.values()))
    assert day["live"][0]["version"] == "first" and day["live:ours"][0]["version"] == "ours"


def test_offset_variant_cadence_keeps_the_same_issue_default_and_receipts(tmp_path, monkeypatch):
    import numpy as np

    now = int(time.time()) // STEP * STEP - 2 * STEP
    store = seeded(tmp_path / "store" / "fdmr.sqlite", now)
    rdir = region_with_versions(tmp_path)
    lake = linked_reach(tmp_path / "lake", now, "the first model", b"FIRST")
    ours = linked_reach(tmp_path / "ours", now, "another model", b"OURS")
    path = tmp_path / "store" / "ledger" / "test-colorado.sqlite"
    db = ledger.connect(path)
    db.executemany("INSERT INTO cycles VALUES (?,?,?,?)", [
        (now - 3600, "live", now - 3500, "{}"),
        (now - 7 * 3600, "live:ours", now - 7 * 3600 + 100, "{}")])
    db.commit()
    db.close()
    point = {"reach": "lake", "source": "test", "site": "A", "parameter": "discharge",
             "field": "flow", "element": 0, "name": "A"}
    monkeypatch.setattr(ledger, "check_points", lambda *args: [point])
    monkeypatch.setattr(ledger, "series", lambda *args: (now, 3600, np.ones((400, 1))))
    cdir = publish.publish(rdir, store, tmp_path / "publish", days=2, datums={}, ahead=2,
                          extra_reaches=[lake], versions={"ours": [ours]})
    issue = ledger.stamp(read(cdir / "index.json")["now"])
    db = ledger.connect(path)
    assert {r[0] for r in db.execute("SELECT kind FROM cycles WHERE cycle=?", (issue,))} == {"live", "live:ours"}
    receipts = db.execute("SELECT published FROM publication_receipts WHERE cycle=?", (issue,)).fetchall()
    assert len(receipts) == 2 and receipts[0] == receipts[1]
    assert receipts[0][0] >= now
    db.close()


def test_a_version_from_another_run_is_left_out_and_the_default_stands(tmp_path):
    now = int(time.time()) // STEP * STEP - 2 * STEP
    store = seeded(tmp_path / "store" / "fdmr.sqlite", now)
    rdir = region_with_versions(tmp_path)
    lake = linked_reach(tmp_path / "lake", now, "the first model", b"FIRST")
    old = linked_reach(tmp_path / "ours", now - 6 * 3600, "another model", b"OURS")
    cdir = publish.publish(rdir, store, tmp_path / "publish", days=2, datums={}, ahead=2, extra_reaches=[lake],
                           versions={"ours": [old]})
    index = read(cdir / "index.json")
    assert not (cdir / "versions").exists() or not any((cdir / "versions").iterdir())
    assert [x["id"] for x in index["versions"]["list"]] == ["first"]
    assert index["versions"]["list"][0]["own"] == []
    assert index["status"] == "degraded"
    assert any(p["step"] == "version ours (left out of this cycle)" and "is from" in p["error"] for p in index["problems"])
    # None given at all: the same, said plainly.
    cdir = publish.publish(rdir, store, tmp_path / "publish", days=2, datums={}, ahead=2, extra_reaches=[lake])
    index = read(cdir / "index.json")
    assert [x["id"] for x in index["versions"]["list"]] == ["first"]
    assert any("none of its reaches" in p["error"] for p in index["problems"])


def test_a_region_with_one_version_publishes_as_before(tmp_path):
    """The Rhine-Meuse's case: no [versions], so no `versions`, no folder, and
    a version given anyway is a problem, not a folder."""
    now = int(time.time()) // STEP * STEP - 2 * STEP
    store = seeded(tmp_path / "store" / "fdmr.sqlite", now)
    cdir = publish.publish(REGION, store, tmp_path / "publish", days=2, datums={}, ahead=2)
    index = read(cdir / "index.json")
    assert "versions" not in index and "version" not in index and not (cdir / "versions").exists()
    cdir = publish.publish(REGION, store, tmp_path / "publish", days=2, datums={}, ahead=2,
                           versions={"ours": [tmp_path / "nowhere"]})
    index = read(cdir / "index.json")
    assert "versions" not in index and not (cdir / "versions").exists()
    assert any(p["step"] == "versions" for p in index["problems"])


def test_a_hindcast_or_a_whatif_is_the_default_version_only(tmp_path):
    now = int(time.time()) // STEP * STEP - 2 * STEP
    store = seeded(tmp_path / "store" / "fdmr.sqlite", now)
    rdir = region_with_versions(tmp_path)
    cdir = publish.publish(rdir, store, tmp_path / "publish", days=2, datums={}, ahead=2, as_of=now - 3600)
    index = read(cdir / "index.json")
    assert index["version"] == "first" and "versions" not in index and not (cdir / "versions").exists()


def test_the_regions_versions_are_checked_where_they_are_read(tmp_path):
    rhine = load_region(ROOT / "regions" / "rhine-meuse")
    assert rhine.versions is None
    delta = load_region(ROOT / "regions" / "sf-bay-delta")
    assert delta.versions["default"] == "dsm2" and list(delta.versions["versions"]) == ["dsm2", "ours"]
    # The shadow publishes the version the region declares.
    import tomllib

    dsm2 = tomllib.loads((ROOT / "regions" / "sf-bay-delta" / "dsm2.toml").read_text(encoding="utf-8"))
    assert dsm2["shadow"]["version"] in delta.versions["versions"]
    assert dsm2["shadow"]["version"] != delta.versions["default"]
    bad = [
        VERSIONS.replace('default = "first"', 'default = "third"'),
        VERSIONS.replace('about = "The region\'s own models."\n', ""),
        VERSIONS.replace("[versions.ours]", "[versions.Ours]"),
        VERSIONS.replace('default = "first"', 'default = "first"\ncolour = "red"'),
    ]
    for i, table in enumerate(bad):
        with pytest.raises(ValueError):
            load_region(region_with_versions(tmp_path / str(i), table))


def test_a_versions_file_is_written_beside_and_never_in_place(tmp_path):
    """A version's folder hard-links the default's files: making its own
    overlays must not change the default's."""
    a = tmp_path / "a.json"
    a.write_text('{"model": "first"}', encoding="utf-8")
    b = tmp_path / "v" / "a.json"
    publish._link(a, b)
    assert os.path.samefile(a, b)
    publish._write(b, {"model": "ours"})
    assert read(a) == {"model": "first"} and read(b) == {"model": "ours"}


def test_the_shadow_publishes_transport_and_geometry_from_the_same_expanded_grid(tmp_path, monkeypatch):
    from fdmr_runner import solver_publish

    rdir = tmp_path / "region"
    rdir.mkdir()
    (rdir / "dsm2.toml").write_text('[shadow]\ndays = 21\nversion = "ours"\n', encoding="utf-8")
    pub = tmp_path / "published"
    pub.mkdir()
    reach = {"id": "delta", "flow_source": "dsm2 run R"}
    (pub / "reach.json").write_text(json.dumps(reach), encoding="utf-8")
    got = {}
    transport, net, rivers, ground = object(), object(), [object()], [object()]

    def publish(cfg, region_dir, run_dir, reference_reach, result, network, added, blocks, out_root):
        got.update(region=region_dir, run=run_dir, reference=reference_reach, result=result, net=network,
                   rivers=added, ground=blocks, out=out_root)
        return out_root / "20261129T0615Z"

    def run(cfg, run_dir, days, then=None, *, region_dir=None):
        assert region_dir == rdir and days == 21
        return {"published": str(then(transport, net, rivers, ground))}

    monkeypatch.setattr(solver_publish, "publish", publish)
    monkeypatch.setattr(shadow, "run", run)
    assert shadow.main([str(rdir), str(tmp_path / "runs"), str(pub), "--versions", str(tmp_path / "versions")]) == 0
    assert got == {"region": rdir, "run": tmp_path / "runs" / "R", "reference": pub,
                   "result": transport, "net": net, "rivers": rivers, "ground": ground,
                   "out": tmp_path / "versions" / "ours"}
    result = read(pub / "shadow.json")
    assert result["ok"] is True and result["version"] == "ours"
    assert result["published"].endswith("20261129T0615Z")


def test_a_shadow_whose_version_fails_to_publish_keeps_its_comparison(tmp_path, monkeypatch):
    rdir = tmp_path / "region"
    rdir.mkdir()
    (rdir / "dsm2.toml").write_text("[shadow]\ndays = 21\nversion = \"ours\"\n", encoding="utf-8")
    pub = tmp_path / "published" / "20261129T0615Z"
    pub.mkdir(parents=True)
    (pub / "reach.json").write_text(json.dumps({"id": "delta", "flow_source": "dsm2 run R"}), encoding="utf-8")

    def run(cfg, run_dir, days, then=None, *, region_dir=None):
        out = {"checks": []}
        try:
            out["published"] = str(then(None, None, [], []))
        except Exception as e:  # as run() records it
            out["publish_error"] = str(e)
        return out

    monkeypatch.setattr(shadow, "run", run)
    assert shadow.main([str(rdir), str(tmp_path / "runs"), str(pub), "--versions", str(tmp_path / "versions")]) == 1
    s = read(pub / "shadow.json")
    assert s["ok"] is True and s["publish_error"] and s["checks"] == []
    # Without --versions, nothing is published and no version is named.
    (pub / "shadow.json").unlink()
    monkeypatch.setattr(shadow, "run", lambda cfg, run_dir, days, then=None, **kw: {"then": then is None})
    assert shadow.main([str(rdir), str(tmp_path / "runs"), str(pub)]) == 0
    assert read(pub / "shadow.json")["then"] is True and "version" not in read(pub / "shadow.json")


def test_publish_takes_versions_as_id_and_folder(tmp_path, monkeypatch):
    seen = {}
    monkeypatch.setattr(publish, "publish", lambda *a, **kw: seen.update(kw) or (tmp_path / "c"))
    monkeypatch.setattr(publish, "held_datums", lambda region, store: {})
    monkeypatch.setattr(publish, "prune", lambda out, keep: [])
    (tmp_path / "c").mkdir()
    publish.main([str(REGION), str(tmp_path / "s.sqlite"), str(tmp_path / "out"),
                  "--version", "ours=/a/latest", "--version", "ours=/b/latest", "--version", "two=/c/latest"])
    assert seen["versions"] == {"ours": [Path("/a/latest"), Path("/b/latest")], "two": [Path("/c/latest")]}
    with pytest.raises(SystemExit):
        publish.main([str(REGION), str(tmp_path / "s.sqlite"), str(tmp_path / "out"), "--version", "ours"])




def test_version_handoffs_use_replaced_geometry_indices_and_hide_carried_rivers(tmp_path, monkeypatch):
    from types import SimpleNamespace
    from fdmr_runner import handoff

    (tmp_path / "geometry").mkdir()
    geo = {"elements": [{"id": "added", "river": "river"}, {"id": 9}, {"id": 7}]}
    (tmp_path / "geometry" / "delta.json").write_text(json.dumps(geo))
    (tmp_path / "geometry" / "bay.json").write_text('{}')
    region = SimpleNamespace(handoffs=[{"from": "river", "to": "delta", "node": 42, "drawn_by_from": [7]}])
    index = {"reaches": [{"id": "river"}, {"id": "delta", "network": True}, {"id": "bay", "dims": 2}],
             "handoffs": [{"from": "river", "to": "delta", "node": 42, "hidden": [99]},
                          {"from": "delta", "to": "bay", "junctions": [{"node": 99}]}]}
    monkeypatch.setattr(handoff, "network_to_mesh", lambda a, ag, b, bg:
                        {"from": a, "to": b, "junctions": [{"node": len(ag["elements"])}]})
    publish.version_handoffs(region, tmp_path, index, {"delta"})
    assert index["handoffs"][0]["hidden"] == [0, 2]
    assert index["handoffs"][1]["junctions"] == [{"node": 3}]


@pytest.mark.parametrize("declared, expected_channels", [(False, None), (True, None), (True, ["mouth", "gap"])])
def test_version_network_handoffs_keep_declared_channel_support_checks(tmp_path, declared, expected_channels):
    from types import SimpleNamespace

    (tmp_path / "geometry").mkdir()
    network = {
        "nodes": [{"id": 1, "lon": .5, "lat": .5}, {"id": 2, "lon": 2., "lat": .5},
                  {"id": 3, "lon": 3., "lat": .5}],
        "elements": [{"id": 1, "name": "mouth", "up": 1, "down": 2},
                     {"id": 2, "name": "gap", "up": 2, "down": 3}],
        "lines": [[[.5, .5], [2., .5]], [[2., .5], [3., .5]]]}
    receiving = {"lon": [0., 1., 1., 0.], "lat": [0., 0., 1., 1.],
                 "x": [0., 100000., 100000., 0.], "y": [0., 0., 100000., 100000.],
                 "triangles": [[0, 1, 2], [0, 2, 3]]}
    for name, geometry in (("delta", network), ("bay", receiving)):
        (tmp_path / "geometry" / f"{name}.json").write_text(json.dumps(geometry))
    declaration = {"from": "delta", "to": "bay"}
    if expected_channels is not None:
        declaration["expected_channels"] = expected_channels
    region = SimpleNamespace(handoffs=[declaration] if declared else [])
    index = {"status": "ok", "reaches": [{"id": "delta", "network": True}, {"id": "bay", "dims": 2}],
             "handoffs": [{"from": "delta", "to": "bay", "cuts": [{"element": 99}]}]}
    publish.version_handoffs(region, tmp_path, index, {"delta"})
    [join] = index["handoffs"]
    assert [cut["element"] for cut in join["cuts"]] == [0]
    if expected_channels is None:
        assert join["support"] == "supported" and index["status"] == "ok"
        assert "problems" not in index
    else:
        assert join["support"] == "partial" and index["status"] == "degraded"
        assert [item["channel"] for item in join["unsupported"]] == ["gap"]
        assert any(p["step"] == "handoff delta to bay" and "gap" in p["error"] for p in index["problems"])
