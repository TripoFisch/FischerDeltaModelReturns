"""Where a depth-averaged block's well-mixed assumption breaks (#181):
Fischer's estuarine Richardson number, the stratified flag and salt reaching
a seam (fdmr_plugins.stratification)."""

import math
from pathlib import Path

import numpy as np
import pytest

from fdmr_plugins import stratification as st

ROOT = Path(__file__).resolve().parents[2]
HOUR = 3600


def test_density_is_eos80s_check_values():
    # UNESCO 1981 (ref:unesco1981), the equation of state's one-atmosphere check values.
    assert st.density(0.0, 5.0) == pytest.approx(999.96675, abs=1e-4)
    assert st.density(35.0, 5.0) == pytest.approx(1027.67547, abs=1e-4)
    assert st.density(35.0, 25.0) == pytest.approx(1023.34306, abs=1e-4)


def tide(days=4, step=900, qf=(1500.0, 0.0), qa=(4000.0, 4000.0), area=(4000.0, 4000.0), sal=(25.0, 0.2), fresh=None):
    """Each channel's flow, area and salinity over a tide: its salinity swings with the tide's excursion from
    `fresh` (at low water slack) to `sal` (at high water slack), or stays at `sal` where `fresh` is None."""
    t = np.arange(0, days * 86_400, step, dtype=float)
    w = np.sin(2 * math.pi * t / st.M2_S)[:, None]
    q = np.asarray(qf)[None, :] + np.asarray(qa)[None, :] * w
    a = np.broadcast_to(np.asarray(area, dtype=float), q.shape).copy()
    hi = np.asarray(sal, dtype=float)[None, :]
    lo = hi if fresh is None else np.asarray(fresh, dtype=float)[None, :]
    s = lo + (hi - lo) * (1 - np.cos(2 * math.pi * t / st.M2_S))[:, None] / 2
    return t, q, a, s


def test_ri_e_is_fischers_number_for_a_known_estuary():
    # A channel 400 m wide, its river 1500 m3/s, the tide's flow 4000 m3/s about it over 4000 m2: velocity
    # amplitude 1 m/s, its rms 1/sqrt 2; the tide carries the river's water at 0.2 psu and the sea's at 25 past
    # it (a second channel fresh throughout).
    t, q, a, s = tide(fresh=(0.2, 0.2))
    ri, ut = st.richardson(t, q, a, [400.0, 400.0], s)
    mid = len(t) // 2
    assert ut[mid, 0] == pytest.approx(1 / math.sqrt(2), rel=0.01)
    drho = (st.density(25.0) - st.density(0.2)) / st.density(25.0)
    want = drho * st.G * 1500.0 / (400.0 * (1 / math.sqrt(2)) ** 3)
    assert ri[mid, 0] == pytest.approx(want, rel=0.02)
    assert 0.8 < ri[mid, 0] < 3  # the Nieuwe Waterweg's order at a middling flow: stratified, as it is
    assert ri[mid, 1] == 0.0  # fresh water: no salt to stratify it


def test_a_wedge_is_flagged_and_fresh_water_is_not():
    t, q, a, s = tide(qf=(1500.0, 300.0), qa=(4000.0, 4000.0), sal=(25.0, 0.3), fresh=(0.3, 0.3))
    ri, out = st.check(t, q, a, [400.0, 400.0], s, ["waterweg", "lek"], ["sea", "a"], ["a", "b"], [10_000.0, 10_000.0],
                       [], {}, "well-mixed")
    assert out["law"] == "estuarine-richardson" and out["assumed"] == "well-mixed"
    assert out["thresholds"] == {"well_mixed_below": 0.08, "stratified_above": 0.8, "fresh_psu": 0.5}
    assert {e["channel"] for e in out["stratified"]} == {"waterweg"} and out["flagged"]
    e = out["stratified"][0]
    assert e["steps"] == len(t) and e["ri_e_max"] > 0.8 and e["from"] < e["to"]
    assert (ri[:, 1] == 0).all()
    # A block that assumes a layered profile is not flagged for it: only well-mixed is checked.
    _, other = st.check(t, q, a, [400.0, 400.0], s, ["waterweg", "lek"], ["sea", "a"], ["a", "b"], [1.0, 1.0], [], {},
                        "two-layer-exchange")
    assert other["stratified"] == [] and other["stratified_steps"] == out["stratified_steps"] > 0
    # Partly mixed: a lower river flow and more tide.
    t, q, a, s = tide(qf=(1000.0, 300.0), qa=(6000.0, 6000.0), sal=(15.0, 0.3), fresh=(0.3, 0.3))
    ri, out = st.check(t, q, a, [600.0, 600.0], s, ["x", "y"], ["a", "b"], ["b", "c"], [1.0, 1.0], [], {}, "well-mixed")
    assert 0.08 < ri[len(t) // 2, 0] < 0.8 and out["stratified"] == [] and out["partly_mixed_steps"] > 0


def test_a_still_brackish_slough_is_not_flagged_on_its_stillness():
    # #181's check of the Delta's run of 2 Dec 2026 06:15Z: Paradise Cut's dead end (DSM2 channel 185), 23 m wide
    # and 3 m deep, 0.43 m3/s through it, its rms tidal velocity 0.0015 m/s, its water 2.05 to 2.15 psu all day
    # (the San Joaquin's and the farms' salt); the network's freshest, the Sacramento's, 0.02 psu.
    ut = 0.0015
    t, q, a, s = tide(qf=(0.43, 1500.0), qa=(ut * math.sqrt(2) * 69.0, 4000.0), area=(69.0, 4000.0),
                      sal=(2.15, 0.02), fresh=(2.05, 0.02))
    names, ups, downs, lengths = ["185", "sacramento"], [151, 1], [152, 2], [1376.2, 10_000.0]
    ri, out = st.check(t, q, a, [23.0, 400.0], s, names, ups, downs, lengths, [], {}, "well-mixed")
    # Taking the network's freshest for drho, as before, Ri_E was about 90,000, the run's median for the channel
    # (2.7 million at its stillest):
    old = (st.density(2.15) - st.density(0.02)) / st.density(2.15) * st.G * 0.43 / (23.0 * ut**3)
    assert old == pytest.approx(9e4, rel=0.05)
    # No fresher water reaches it, so nothing can layer it, however still it is.
    assert (ri == 0).all() and out["stratified_steps"] == 0 and out["stratified"] == [] and not out["flagged"]
    # Still water that saltier water does reach (the Haringvliet behind its sluices, a gated outfall in the Suisun
    # Marsh) is flagged: with nothing to stir it, the saltier water layers.
    t, q, a, s = tide(qf=(0.43, 1500.0), qa=(ut * math.sqrt(2) * 69.0, 4000.0), area=(69.0, 4000.0),
                      sal=(4.0, 0.02), fresh=(2.05, 0.02))
    ri, out = st.check(t, q, a, [23.0, 400.0], s, names, ups, downs, lengths, [], {}, "well-mixed")
    assert [e["channel"] for e in out["stratified"]] == ["185"] and (ri[:, 1] == 0).all()


def test_salt_within_a_tidal_excursion_of_a_seam_is_flagged():
    # Three channels in a row, 6 km each, sea - a - b - c; a seam at c (a river that carries no salt).
    # The tide's rms velocity 0.5 m/s: its excursion sqrt(2) 0.5 T / pi, about 10 km.
    t = np.arange(0, 3 * 86_400, 900, dtype=float)
    w = np.sin(2 * math.pi * t / st.M2_S)[:, None]
    q = 100.0 + np.array([[2828.4, 2828.4, 2828.4]]) * w
    a = np.full(q.shape, 4000.0)
    seam = [{"port": "net:9", "node": "9", "joins": "river:port:mouth", "why": "river carries no salt"}]
    names, ups, downs, lengths = ["one", "two", "three"], ["sea", "a", "b"], ["a", "b", "c"], [6000.0] * 3
    salty_far = np.broadcast_to([20.0, 0.2, 0.2], q.shape)
    _, out = st.check(t, q, a, [400.0] * 3, salty_far, names, ups, downs, lengths, seam, {"9": "c"}, "well-mixed")
    assert out["seams"] == []  # salt 12 km and more from the seam: not reaching it
    salty_near = np.broadcast_to([20.0, 6.0, 0.2], q.shape)
    _, out = st.check(t, q, a, [400.0] * 3, salty_near, names, ups, downs, lengths, seam, {"9": "c"}, "well-mixed")
    (s,) = out["seams"]
    assert s["node"] == "9" and s["channels"] == ["two"] and s["salinity_max"] == pytest.approx(6.0, abs=0.01)
    assert s["why"] == "river carries no salt" and out["flagged"]


def test_the_rhine_meuse_rivers_are_seams_and_the_sea_is_not():
    got = {s["node"]: s for s in st.seams(ROOT / "regions" / "rhine-meuse", "tidal")}
    assert set(got) == {"9", "6", "14", "30"}  # Gorinchem, Hagestein, Heusden, Ketelmeer
    assert got["9"]["why"] == "waal carries no salt" and got["9"]["joins"] == "waal:port:mouth"
    assert got["30"]["why"] == "ijssel carries no salt" and got["30"]["joins"] == "ijssel:port:mouth"
    assert st.vertical_of(ROOT / "regions" / "rhine-meuse", "tidal") == "well-mixed"


def test_ri_e_is_written_into_each_days_quality_file(tmp_path):
    import fdmr_py

    (tmp_path / "r").mkdir()
    t0 = 1_800_000_000 // 86_400 * 86_400
    fdmr_py.write_field_file(str(tmp_path / "r" / "d.quality.fdf"), "r:quality", 1, 2, 1, 4, t0, 900,
                             [("salinity", "psu", True, [1.0] * 8)])
    times = t0 + 900 * np.arange(6)
    ri = np.array([[0.1, np.inf]] * 6) * np.arange(1, 7)[:, None]
    st.add_to_days(tmp_path, "r", ["d"], ri, times)
    _, _, n, _, steps, _, _, f = fdmr_py.read_field_file(str(tmp_path / "r" / "d.quality.fdf"))
    v = dict((a, c) for a, _, c in f)
    assert list(v) == ["salinity", "ri_e"]
    got = np.array(v["ri_e"]).reshape(steps, n)
    assert got[:, 0] == pytest.approx([0.1, 0.2, 0.3, 0.4], abs=1e-3) and (got[:, 1] == st.RI_CAP).all()


def test_a_carved_blocks_cut_is_a_seam_both_ways(tmp_path):
    import shutil

    from fdmr_plugins import carve

    rm = tmp_path / "rm"
    shutil.copytree(ROOT / "regions" / "rhine-meuse", rm)
    carve.write_carve(rm, "tidal", "lek-reach", carve.Selection(channels=("lek",)), {}, "ref:rws_ddapi")
    got = {(s["port"], s["node"]): s["why"] for s in st.seams(rm, "tidal")}
    assert got[("tidal:lek-reach@kinderdijk", "kinderdijk")] == "lek-reach carries it in one layer"
    assert got[("lek-reach:kinderdijk", "kinderdijk")] == "tidal carries it in one layer"
