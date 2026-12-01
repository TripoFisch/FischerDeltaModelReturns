"""The kinds of place a region's network channels and pools are (#32):
regions/<id>/places.toml as each cycle publishes it, places.json."""

from fdmr_runner.publish import places_json


def test_places_json_gives_each_reachs_kinds_and_burial(tmp_path):
    (tmp_path / "places.toml").write_text(
        """
[substances]
foc = { value = 0.02, source = "ref:usgs_freeport_poc" }
[substances.risk.mercury]
water_share = { value = 0.02, source = "ref:cvrwqcb2010hgstaff" }
what = "words"
[delta]
channels = "channel"
burial = { accretion_cm_yr = 3.15576, mixed_cm = 10.0, source = "ref:usgs_freeport_poc" }
[delta.pools]
franks_tract = { kind = "flooded-island", source = "ref:cdfw_frankstract" }
liberty = { kind = "tidal-wetland", source = "ref:lacy2023" }
""",
        encoding="utf-8",
    )
    p = places_json(tmp_path)
    d = p["reaches"]["delta"]
    assert d["channels"] == "channel"
    assert d["pools"] == {"franks_tract": "flooded-island", "liberty": "tidal-wetland"}
    # 3.15576 cm a year is 1e-9 m/s.
    assert abs(d["burial"]["accretion_m_s"] - 1e-9) < 1e-15
    assert d["burial"]["mixed_m"] == 0.1
    # The region's values for the substances, without their sources.
    assert p["substances"] == {"foc": 0.02, "risk": {"mercury": {"water_share": 0.02, "what": "words"}}}


def test_a_region_without_places_publishes_none(tmp_path):
    assert places_json(tmp_path) is None


def test_a_food_web_chain_and_the_light_publish_without_their_sources(tmp_path):
    # #135, #137: a list of links keeps each link's value and what it is; the light's numbers pass as given.
    (tmp_path / "places.toml").write_text(
        """
[substances.light]
lat = 38.05
lon = -122.0
ke0 = { value = 0.77, source = "ref:cloern1987" }
ke_per_ssc = { value = 0.06, source = "ref:cloern1987" }
[substances.risk.selenium]
chain = [
  { value = 3317.0, source = "ref:presser2013se", what = "Kd" },
  { value = 1.3, source = "ref:presser2013se", what = "TTF" },
]
criterion_mg_kg = { value = 8.0, source = "ref:sfbrwqcb2015se" }
[delta]
channels = "channel"
[delta.pools]
""",
        encoding="utf-8",
    )
    s = places_json(tmp_path)["substances"]
    assert s["light"] == {"lat": 38.05, "lon": -122.0, "ke0": 0.77, "ke_per_ssc": 0.06}
    assert s["risk"]["selenium"] == {
        "chain": [{"value": 3317.0, "what": "Kd"}, {"value": 1.3, "what": "TTF"}],
        "criterion_mg_kg": 8.0,
    }

