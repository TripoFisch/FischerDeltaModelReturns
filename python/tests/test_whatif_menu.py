"""The visitors' what-if menu, shared runs and spare-time runs (#159,
fdmr_runner.whatif_menu): one run per item per period, whoever asks; the
public only where the menu lets it; the owner's first in the queue; a
spare-time run only when the host has been quiet."""

import json
import shutil
import threading
from pathlib import Path

import pytest

from fdmr_runner import whatif, whatif_menu

ROOT = Path(__file__).resolve().parents[2]
MENU = """
period_h = 6
visitors_may_ask = {ask}
[spare]
enabled = true
busy_below = 0.25
quiet_min = 30
[[item]]
id = "low"
title = "Low release"
change = "dam-release"
reach = "river"
flow_m3s = 100.0
hours = 72
[[item]]
id = "high"
title = "High release"
change = "dam-release"
reach = "river"
flow_m3s = 900.0
"""


def code_with_menu(tmp_path: Path, ask: bool) -> Path:
    code = tmp_path / "code"
    shutil.copytree(ROOT / "regions" / "test-colorado", code / "regions" / "test-colorado")
    (code / "regions" / "test-colorado" / "whatif_menu.toml").write_text(MENU.format(ask="true" if ask else "false"), encoding="utf-8")
    return code


@pytest.fixture(params=[False, True])
def menu_endpoint(tmp_path, request):
    from test_whatif import call  # noqa: F401  (the endpoint's caller)

    code = code_with_menu(tmp_path, request.param)
    key_file = tmp_path / "key"
    key = whatif.new_key(key_file)
    srv = whatif.server("127.0.0.1", 0, tmp_path / "jobs", key_file, {"test-colorado"}, code)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    yield f"http://127.0.0.1:{srv.server_address[1]}", key, tmp_path / "jobs", request.param
    srv.shutdown()


def test_a_menu_item_is_one_shared_run_and_visitors_ask_only_where_the_menu_lets_them(menu_endpoint):
    from test_whatif import call

    url, key, jobs, ask = menu_endpoint
    code, m = call(f"{url}/whatif/menu/test-colorado")
    assert code == 200 and [i["state"] for i in m["items"]] == ["none", "none"] and m["visitors_may_ask"] is ask
    assert call(f"{url}/whatif/menu/atlantis")[0] == 404
    assert call(f"{url}/whatif/menu/test-colorado/nothing", "POST")[0] == 404
    code, first = call(f"{url}/whatif/menu/test-colorado/low", "POST")
    if not ask:
        assert code == 403  # the owner's #131 decision: no load from the public
        code, first = call(f"{url}/whatif/menu/test-colorado/low", "POST", key=key)
    assert code == 202 and not first["shared"]
    # Whoever asks next gets the same run.
    code, again = call(f"{url}/whatif/menu/test-colorado/low", "POST")
    assert code == 200 and again["shared"] and again["id"] == first["id"]
    code, m = call(f"{url}/whatif/menu/test-colorado")
    low = next(i for i in m["items"] if i["id"] == "low")
    assert low["state"] == "queued" and low["whatif"] == first["id"] and low["place"] == 1
    sp = json.loads((jobs / first["id"] / "spec.json").read_text())
    (e,) = sp["edits"]
    assert e["change"] == "dam-release" and e["from"].endswith(":00Z") and e["to"] is not None
    assert not whatif.check(sp, {"test-colorado"})  # a menu item is a valid what-if
    st = whatif.status(first["id"], jobs)
    assert st["who"] == ("visitor" if ask else "owner") and st["menu"]["item"] == "low"


def test_the_owners_run_first_then_visitors_then_spare_time(tmp_path):
    jobs = tmp_path / "jobs"
    s = whatif.enqueue({"region": "x", "edits": [{}]}, jobs, now=1_000, who="spare")["id"]
    v = whatif.enqueue({"region": "x", "edits": [{}]}, jobs, now=2_000, who="visitor")["id"]
    o = whatif.enqueue({"region": "x", "edits": [{}]}, jobs, now=3_000)["id"]
    assert whatif.queued(jobs) == [o, v, s]


def test_the_period_is_the_6_hourly_cycles():
    assert whatif_menu.period(1_796_144_015) == "20261201T12Z"  # 16:53 UTC
    assert whatif_menu.period_start("20261201T12Z") % (6 * 3600) == 0


def test_quiet_needs_the_whole_stretch_below_the_bar():
    now = 100_000
    calm = [{"t": now - k * 300, "busy": 0.1} for k in range(8)]
    assert whatif_menu.quiet(calm, now, 0.25, 30)
    assert not whatif_menu.quiet(calm[:3], now, 0.25, 30)  # 10 minutes of samples: not long enough
    assert not whatif_menu.quiet([*calm[:4], {"t": now - 1200, "busy": 0.4}, *calm[5:]], now, 0.25, 30)


def test_a_sample_is_the_processors_use_since_the_last_turn(tmp_path):
    seq = iter([(100, 1000), (150, 1200)])
    whatif_menu.sample(tmp_path, 1000, counters=lambda: next(seq))
    got = whatif_menu.sample(tmp_path, 1300, counters=lambda: next(seq))
    assert got == [{"t": 1300, "busy": 0.25}]


def test_a_spare_time_run_is_queued_only_after_a_quiet_stretch(tmp_path):
    code = code_with_menu(tmp_path, False)
    jobs = tmp_path / "jobs"
    counter = {"busy": 0, "total": 0}

    def counters(share=0.05):
        counter["busy"] += int(1000 * share)
        counter["total"] += 1000
        return counter["busy"], counter["total"]

    t = 1_796_140_800  # 12:00 UTC
    got = None
    for k in range(7):  # every 5 minutes: the first turn has nothing to compare with
        got = whatif.spare_turn(jobs, code, now=t + 300 * k, counters=counters)
        if k < 6:
            assert got is None, k  # not yet 30 minutes of quiet samples
    assert got is not None  # six samples, each of the 5 minutes before it: 30 minutes quiet
    st = whatif.status(got, jobs)
    assert st["who"] == "spare" and st["menu"]["item"] == "low"
    # The next waits while one is queued, and the next item comes after.
    assert whatif.spare_turn(jobs, code, now=t + 3000, counters=counters) is None
    whatif._set(got, jobs, status="done")
    nxt = whatif.spare_turn(jobs, code, now=t + 3300, counters=counters)
    assert whatif.status(nxt, jobs)["menu"]["item"] == "high"
    # A busy turn stops it.
    whatif._set(nxt, jobs, status="done")
    assert whatif.spare_turn(jobs, code, now=t + 3600, counters=lambda: counters(0.9)) is None


def test_the_bay_delta_menu_is_valid():
    menu = whatif_menu.load(ROOT / "regions" / "sf-bay-delta")
    assert menu["visitors_may_ask"] is False  # #131
    ids = [i["id"] for i in menu["item"]]
    assert len(ids) == len(set(ids)) >= 4
    region = ROOT / "regions" / "sf-bay-delta"
    for i in ids:
        sp = whatif_menu.spec("sf-bay-delta", menu, i, 1_796_144_015)
        assert not whatif.check(sp, {"sf-bay-delta"}), i
    edits = [whatif_menu.spec("sf-bay-delta", menu, i, 1_796_144_015)["edits"][0] for i in ids]
    rel, br, out = whatif.scenario_of(region, edits)
    rb, out2 = whatif.river_breaches_of(region, edits)
    assert all(o["made"] for o in out + out2), [o for o in out + out2 if not o["made"]]
