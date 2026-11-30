"""What-ifs run on request (#130): the owner's key, the specification's
checks, the endpoint, the queue, the edits made in a copy of the region,
and a changed release carried down a river (fdmr_runner.whatif, scenario)."""

import json
import shutil
import threading
import time
import urllib.error
import urllib.request
from pathlib import Path

import pytest

from fdmr_runner import scenario, whatif

ROOT = Path(__file__).resolve().parents[2]
KNOWN = {"test-colorado", "sf-bay-delta"}


def spec(**over):
    s = {"format": "fdmr-model-edit", "version": [0, 1], "region": "test-colorado", "title": "Higher release",
         "created": "2026-11-29T19:36Z", "base": {"cycle": "2026-11-29T19:00Z"},
         "edits": [{"change": "dam-release", "reach": "river", "flow_m3s": 600.0, "from": "2026-11-30T00:00Z", "to": None}],
         "run": "Not run"}
    s.update(over)
    return s


# --- The key ------------------------------------------------------------------------------------

def test_only_the_keys_hash_is_kept_and_only_that_key_is_taken(tmp_path):
    f = tmp_path / "cfg" / "whatif-key.sha256"
    key = whatif.new_key(f)
    assert key not in f.read_text() and len(f.read_text().strip()) == 64
    assert (f.stat().st_mode & 0o777) in (0o600, 0o666)  # 0o600 where the system keeps modes (not on Windows)
    assert whatif.authorised(f"Bearer {key}", f) == 200
    assert whatif.authorised("Bearer not-the-key", f) == 403
    assert whatif.authorised(None, f) == 401 and whatif.authorised("Basic abc", f) == 401
    assert whatif.authorised(f"Bearer {key}", tmp_path / "none") == 403  # no key set: nobody


# --- The specification -------------------------------------------------------------------------

def test_a_good_specification_has_no_problems():
    assert whatif.check(spec(), KNOWN) == []
    breach = {"change": "levee-breach", "island": "upper_jones", "at": "2026-12-01T12:00Z", "width_m": 100}
    assert whatif.check(spec(region="sf-bay-delta", edits=[breach]), KNOWN) == []


@pytest.mark.parametrize("over, says", [
    ({"format": "x"}, "format"),
    ({"region": "atlantis"}, "region"),
    ({"edits": []}, "edits"),
    ({"edits": [{"change": "teleport"}]}, "change must be"),
    ({"edits": [{"change": "dam-release", "reach": "river", "flow_m3s": -5, "from": "2026-11-30T00:00Z"}]}, "flow_m3s"),
    ({"edits": [{"change": "dam-release", "reach": "river", "flow_m3s": 5, "from": "soon"}]}, "is not a time"),
    ({"edits": [{"change": "dam-release", "reach": "river", "flow_m3s": 5, "from": "2026-11-30T00:00Z",
                 "to": "2026-11-29T00:00Z"}]}, "after"),
    ({"edits": [{"change": "value", "name": "x"}]}, "names its block"),
])
def test_a_bad_specification_says_what_is_wrong(over, says):
    assert any(says in p for p in whatif.check(spec(**over), KNOWN))


# --- The endpoint ----------------------------------------------------------------------------

@pytest.fixture
def endpoint(tmp_path):
    key_file = tmp_path / "key"
    key = whatif.new_key(key_file)
    srv = whatif.server("127.0.0.1", 0, tmp_path / "jobs", key_file, KNOWN)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    yield f"http://127.0.0.1:{srv.server_address[1]}", key, tmp_path / "jobs"
    srv.shutdown()


def call(url, method="GET", body=None, key=None):
    data = json.dumps(body).encode() if body is not None else None
    req = urllib.request.Request(url, data=data, method=method, headers={"Content-Type": "application/json"})
    if key:
        req.add_header("Authorization", f"Bearer {key}")
    try:
        with urllib.request.urlopen(req, timeout=10) as r:
            return r.status, json.loads(r.read())
    except urllib.error.HTTPError as e:
        return e.code, json.loads(e.read() or b"{}")


def test_the_endpoint_queues_the_owners_what_if_and_refuses_everyone_else(endpoint):
    url, key, jobs = endpoint
    assert call(f"{url}/whatif", "POST", spec())[0] == 401
    assert call(f"{url}/whatif", "POST", spec(), key="guess")[0] == 403
    code, body = call(f"{url}/whatif", "POST", spec(region="atlantis"), key=key)
    assert code == 400 and any("region" in p for p in body["problems"])
    code, body = call(f"{url}/whatif", "POST", spec(), key=key)
    assert code == 202 and body["status"] == "queued" and whatif.ID.match(body["id"])
    assert body["status_url"] == f"runner/whatif/{body['id']}"
    code, st = call(f"{url}/whatif/{body['id']}")
    assert code == 200 and st["status"] == "queued" and st["title"] == "Higher release" and st["region"] == "test-colorado"
    assert json.loads((jobs / body["id"] / "spec.json").read_text())["edits"][0]["flow_m3s"] == 600.0
    assert call(f"{url}/whatif/20990101T0000Z-abcdef")[0] == 404
    assert call(f"{url}/whatif/../../etc")[0] == 404
    assert call(f"{url}/whatif", "PUT", spec(), key=key)[0] == 405
    assert call(f"{url}/other", "POST", spec(), key=key)[0] == 404


def test_the_queue_holds_only_so_many(endpoint):
    url, key, _ = endpoint
    for _ in range(whatif.MAX_QUEUED):
        assert call(f"{url}/whatif", "POST", spec(), key=key)[0] == 202
    assert call(f"{url}/whatif", "POST", spec(), key=key)[0] == 429


# --- The queue -----------------------------------------------------------------------------------

@pytest.fixture
def locks(tmp_path, monkeypatch):
    from fdmr_runner import lock

    monkeypatch.setattr(lock, "CYCLE_LOCK", tmp_path / ".cycle.lock")
    monkeypatch.setattr(lock, "EXPERIMENT_LOCK", tmp_path / ".experiment.lock")
    monkeypatch.setattr(lock, "POLL_S", 0.01)
    return tmp_path


def test_the_oldest_job_runs_first_and_its_outcome_is_recorded(locks):
    jobs = locks / "jobs"
    a = whatif.enqueue(spec(title="a"), jobs, now=1_000_000)["id"]
    b = whatif.enqueue(spec(title="b"), jobs, now=2_000_000)["id"]
    ran = []

    def runner(jid, jobs):
        ran.append(jid)
        if jid == b:
            raise RuntimeError("the Delta's run failed")
        return {"published": f"data/test-colorado/whatif/{jid}/current/"}

    assert whatif.work_once(jobs, runner) == a
    assert whatif.status(a, jobs)["status"] == "done" and whatif.status(a, jobs)["published"].endswith("/current/")
    assert whatif.work_once(jobs, runner) == b
    st = whatif.status(b, jobs)
    assert st["status"] == "failed" and "Delta" in st["error"]
    assert whatif.work_once(jobs, runner) is None and ran == [a, b]


def test_no_job_starts_while_a_cycle_runs_and_a_killed_one_is_marked_failed(locks):
    import fcntl

    jobs = locks / "jobs"
    jid = whatif.enqueue(spec(), jobs)["id"]
    with open(locks / ".cycle.lock", "a") as f:
        fcntl.flock(f, fcntl.LOCK_EX)
        assert whatif.work_once(jobs, lambda j, jobs: {}) is None
        fcntl.flock(f, fcntl.LOCK_UN)
    assert whatif.status(jid, jobs)["status"] == "queued"
    whatif._set(jid, jobs, status="running")  # as a job the unit's memory limit stopped would be left
    other = whatif.enqueue(spec(), jobs)["id"]
    assert whatif.work_once(jobs, lambda j, jobs: {}) == other
    assert whatif.status(jid, jobs)["status"] == "failed" and "stopped" in whatif.status(jid, jobs)["error"]


def test_a_job_sent_again_keeps_nothing_from_its_failed_attempt(locks):
    jobs = locks / "jobs"
    jid = whatif.enqueue(spec(), jobs)["id"]
    whatif._set(jid, jobs, status="failed", error="qual failed", finished="x", seconds=1)
    whatif._set(jid, jobs, status="queued")
    assert whatif.work_once(jobs, lambda j, jobs: {"published": "p"}) == jid
    st = whatif.status(jid, jobs)
    assert st["status"] == "done" and "error" not in st and st["published"] == "p"


def test_a_killed_job_is_marked_failed_even_with_nothing_waiting(locks):
    jobs = locks / "jobs"
    jid = whatif.enqueue(spec(), jobs)["id"]
    whatif._set(jid, jobs, status="running")  # killed by the kernel, nothing else queued
    assert whatif.work_once(jobs, lambda j, jobs: {}) is None
    st = whatif.status(jid, jobs)
    assert st["status"] == "failed" and "Send it again" in st["error"]


# --- The edits -----------------------------------------------------------------------------------

def test_locate_finds_a_value_as_the_editor_does():
    text = '[[reaches]]\nid = "a"\nbed_slope = 1e-4\n\n[[reaches]]\nid = "b"\nbed_slope = 2e-4  # NHDPlus\nc = { x = 1,\n  y = 2 }\n'
    assert whatif.locate(text, "reaches[id=b].bed_slope") == (6, 6)
    assert whatif.locate(text, "reaches[id=b].c") == (7, 8)
    assert "could not find" in whatif.locate(text, "reaches[id=z].bed_slope")


def test_value_and_law_edits_are_made_in_the_regions_copy_and_the_rest_reported(tmp_path):
    copy = tmp_path / "region"
    shutil.copytree(ROOT / "regions" / "test-colorado", copy)
    region_toml = (copy / "region.toml").read_text()
    edits = [
        {"block": "river", "change": "value", "name": "bed_slope", "file": "regions/test-colorado/region.toml",
         "at": "reaches[id=river].bed_slope", "sources": ["ref:nhdplus"], "published": 1, "to": 0.0005},
        {"block": "river", "change": "law", "process": "dispersion", "published": "cross-channel-shear", "to": "fischer-longitudinal"},
        {"block": "river", "change": "law", "process": "vertical", "published": "well-mixed", "to": "two-layer"},
        {"block": "river", "change": "port", "port": "release", "quantity": "discharge", "published": "x", "to": "y"},
        {"block": "river", "change": "value", "name": "nowhere", "file": "regions/test-colorado/region.toml",
         "at": "reaches[id=river].nowhere", "sources": [], "published": 1, "to": 2},
        {"block": "river", "change": "value", "name": "outside", "file": "../../etc/passwd", "at": "x", "sources": [], "published": 1, "to": 2},
    ]
    if "bed_slope" not in region_toml:
        pytest.skip("the test region gives no bed slope")
    out, extra = whatif.make_edits(copy, "test-colorado", edits, {"river": "river-routing"})
    made = [o["made"] for o in out]
    assert made == [True, True, False, False, False, False]
    import tomllib

    r = tomllib.loads((copy / "region.toml").read_text())
    assert next(x for x in r["reaches"] if x["id"] == "river")["bed_slope"] == 0.0005
    assert extra["maths"] == {"river": {"dispersion": "fischer-longitudinal"}}
    assert (ROOT / "regions" / "test-colorado" / "region.toml").read_text() == region_toml  # the region itself is untouched


# --- A changed release -------------------------------------------------------------------------

def test_a_changed_release_is_carried_down_to_each_gauge_at_the_waves_speed():
    from fdmr_plugins.river_routing import model
    from fdmr_plugins.river_routing.channel import ChannelShape

    class G:
        def __init__(self, site, role):
            self.source, self.site, self.role, self.parameter = "usgs", site, role, "discharge"

    shape = ChannelShape(area_a=20.0, area_b=0.6, width_a=8.0, width_b=0.3, area_r2=1, width_r2=1, n=20)
    step, n = 900, 400
    records = [model.GaugeRecord(0.0, shape, [100.0] * n), model.GaugeRecord(60_000.0, shape, [120.0] * n)]
    gauges = [G("up", "release"), G("down", "main")]
    t0 = 1_000_000
    change = scenario.Release("river", 300.0, t0 + 100 * step)
    new, added = scenario.carried(records, gauges, [change], t0, step, 60_000.0)
    lag = model.travel_times(60_000.0, records)
    assert lag[0] == 0.0 and lag[1] > 3600
    assert new[0].flow[99] == 100.0 and new[0].flow[100] == 300.0
    k = 100 + int(lag[1] // step) + 2  # past the change's arrival below
    assert new[1].flow[k] == pytest.approx(320.0) and new[1].flow[100] == 120.0
    assert [a.site for a in added] == ["up", "down"]
    assert added[1].at(t0 + k * step) == pytest.approx(200.0) and added[1].at(t0 - 10) == 0.0
    assert added[1].at(t0 + 10 * n * step) == pytest.approx(200.0)  # held past its grid: to the end of the timeline


def test_a_scenario_file_reads_back_as_written(tmp_path):
    p = tmp_path / "s.json"
    scenario.write(p, {"added": [scenario.Added("usgs", "11447650", 0, 900, [0.0, 5.0])],
                       "breaches": [{"name": "whatif_x", "levels": [-4.0], "areas": [1e7]}], "flows": "ours"})
    s = scenario.read(p)
    assert s["added"][0].at(450) == pytest.approx(2.5) and s["flows"] == "ours" and s["breaches"][0]["name"] == "whatif_x"


# --- End to end on the test region ------------------------------------------------------------

def test_a_release_what_if_is_published_beside_the_live_forecast(tmp_path, monkeypatch):
    pytest.importorskip("fdmr_py")
    from test_publish_cycle import STEP, seeded

    data = tmp_path / "data"
    now = int(time.time()) // STEP * STEP - 2 * STEP
    seeded(data / "store" / "fdmr.sqlite", now, days=15).close()
    jobs = data / "whatif"
    s = spec(edits=[{"change": "dam-release", "reach": "river", "flow_m3s": 900.0,
                     "from": scenario.utc(now - 6 * 3600), "to": None}])
    jid = whatif.enqueue(s, jobs)["id"]
    done = whatif.run_job(jid, jobs, data, ROOT)
    assert done["published"] == f"data/test-colorado/whatif/{jid}/current/"
    cur = data / "publish" / "test-colorado" / "whatif" / jid / "current"
    index = json.loads((cur / "index.json").read_text())
    assert index["whatif"]["id"] == jid and index["whatif"]["edits"][0]["made"]
    assert any("release" in a["input"] and "900" in a["how"] for r in index["reaches"] for a in r.get("assumptions", []))
    listing = json.loads((data / "publish" / "test-colorado" / "whatif" / "index.json").read_text())
    assert listing["whatifs"][0]["id"] == jid and listing["whatifs"][0]["path"] == f"{jid}/current/"
    assert "skill" not in index  # nothing kept in the ledger
    assert not (jobs / jid / "work").exists()


def test_a_release_is_changed_only_where_its_change_can_be_carried_on():
    region = ROOT / "regions" / "sf-bay-delta"
    edits = [{"change": "dam-release", "reach": "river", "flow_m3s": 400.0, "from": "2026-12-01T00:00Z", "to": None},
             {"change": "dam-release", "reach": "american", "flow_m3s": 100.0, "from": "2026-12-01T00:00Z"},
             {"change": "dam-release", "reach": "delta", "flow_m3s": 100.0, "from": "2026-12-01T00:00Z"},
             {"change": "levee-breach", "island": "atlantis", "at": "2026-12-01T00:00Z"}]
    releases, breaches, out = whatif.scenario_of(region, edits)
    assert [r.reach for r in releases] == ["river"] and releases[0].end is None
    assert [o["made"] for o in out] == [True, False, False, False]
    assert "joins river" in out[1]["why"] and "islands.toml" in out[3]["why"]


def test_a_breach_takes_its_island_from_the_regions_islands_file(tmp_path):
    region = tmp_path / "region"
    shutil.copytree(ROOT / "regions" / "test-colorado", region)
    (region / "islands.toml").write_text('''
[island.low_tract]
name = "Low Tract"
area_m2 = { value = 2.5e7, source = "ref:dwr2026dsm2input" }
floor_m = { value = -4.0, source = "ref:dwr2026dsm2input" }
centre = { lon = -121.5, lat = 38.0 }
[island.low_tract.breach]
node = 120
width_m = { value = 100.0, source = "ref:dwr2026dsm2input" }
invert_m = { value = -2.0, source = "ref:dwr2026dsm2input" }
coef = { value = 0.4, source = "ref:dwr2026dsm2input" }
''', encoding="utf-8")
    edits = [{"change": "levee-breach", "island": "low_tract", "at": "2026-12-01T12:00Z", "width_m": 150}]
    _, breaches, out = whatif.scenario_of(region, edits)
    (b,) = breaches
    assert out[0]["made"] and b["name"] == "whatif_low_tract" and b["width_m"] == 150.0 and b["invert_m"] == -2.0
    assert b["levels"] == [-4.0] and b["areas"] == [2.5e7] and b["node"] == 120 and b["at"] == scenario.stamp("2026-12-01T12:00Z")
    from fdmr_plugins.dsm2 import breach

    breach.tables([breach.Breach(**{k: tuple(v) if isinstance(v, list) else v for k, v in b.items() if k != "centre"})])


def test_the_regions_breach_site_is_dwrs_own_reservoir_for_the_2004_flood():
    from fdmr_plugins.dsm2 import breach
    from fdmr_plugins.dsm2.network import FT

    _, (b,), out = whatif.scenario_of(ROOT / "regions" / "sf-bay-delta",
                                      [{"change": "levee-breach", "island": "jones_tract", "at": "2026-12-01T12:00Z"}])
    assert out[0]["made"] and b["node"] == 118 and b["width_m"] == pytest.approx(300 * FT)
    grid, _, _ = breach.tables([breach.Breach(**{k: tuple(v) if isinstance(v, list) else v for k, v in b.items() if k != "centre"})])
    assert "whatif_jones_tract  522.72" in grid  # million ft2, as DWR's run took it (ref:mierzwa2005jones)


def test_every_release_the_editor_offers_on_the_bay_delta_reaches_the_deltas_run():
    # The editor offers a release on every river reach with a release gauge that joins no other river
    # (whatif.scenario_of's rule); each must have a gauge whose own series the Delta reads, so the change
    # carries on: Freeport for the Sacramento, a release itself for a one-gauge reach.
    import tomllib

    from fdmr_runner.region import load_region

    r = ROOT / "regions" / "sf-bay-delta"
    reg = load_region(r)
    live = {(f["source"], f["site"], f["parameter"]) for f in tomllib.loads((r / "dsm2.toml").read_text())["live"]}
    river = {x["id"] for x in reg.reaches if x.get("kind") == "river-routing"}
    offered = [x for x in sorted(river) if any(g.role == "release" for g in reg.gauges_for(x))
               and not any(h["from"] == x and h["to"] in river and "node" not in h for h in reg.handoffs)]
    assert "river" in offered and len(offered) >= 2
    for x in offered:
        assert any((g.source, g.site, g.parameter) in live for g in reg.gauges_for(x) if g.role in ("release", "main")), x


@pytest.mark.parametrize("rule", [
    'release_rule = { release_forecast = { group = "LowerColorado", point = "GLDA3R" } }',
    'release_rule = { reservoir_source = "cdec", flood_pool_source = "usace-spk", reservoir = "LAKE", report = "Lake", '
    'inflow = { group = "LowerColorado", point = "GLDA3" } }',
])
def test_a_release_what_if_on_a_river_whose_release_has_a_rule(tmp_path, rule):
    # Regression (#130, fixed in ecba3bf): publish_river's import of the release-rules module, reached only
    # for a release gauge with a `release_rule` (every Bay-Delta dam's), replaced its `releases` argument,
    # so the live service's first job failed. The rule here has nothing in the store: it is held.
    pytest.importorskip("fdmr_py")
    from test_publish_cycle import STEP, seeded

    code = tmp_path / "code"
    shutil.copytree(ROOT / "regions" / "test-colorado", code / "regions" / "test-colorado")
    (code / "ui" / "public").mkdir(parents=True)
    shutil.copyfile(ROOT / "ui" / "public" / "blocks.json", code / "ui" / "public" / "blocks.json")
    toml = code / "regions" / "test-colorado" / "region.toml"
    text = toml.read_text(encoding="utf-8")
    assert text.count('role = "release"\n') == 1
    toml.write_text(text.replace('role = "release"\n', f'role = "release"\n{rule}\n'), encoding="utf-8")
    data = tmp_path / "data"
    now = int(time.time()) // STEP * STEP - 2 * STEP
    seeded(data / "store" / "fdmr.sqlite", now, days=15).close()
    jobs = data / "whatif"
    jid = whatif.enqueue(spec(edits=[{"change": "dam-release", "reach": "river", "flow_m3s": 900.0,
                                      "from": scenario.utc(now - 6 * 3600), "to": None}]), jobs)["id"]
    whatif.run_job(jid, jobs, data, code)
    index = json.loads((data / "publish" / "test-colorado" / "whatif" / jid / "current" / "index.json").read_text())
    how = [a["how"] for r in index["reaches"] for a in r.get("assumptions", []) if "release" in a["input"]]
    assert any("held" in h for h in how)  # the rule ran, with nothing to go on
    assert any("set to 900 m3/s" in h for h in how)  # and the what-if's release was carried down the river
