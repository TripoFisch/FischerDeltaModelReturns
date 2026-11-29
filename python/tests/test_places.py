"""The kinds of place a region's network channels and pools are (#32):
regions/<id>/places.toml as each cycle publishes it, places.json."""

from fdmr_runner.publish import places_json


def test_places_json_gives_each_reachs_kinds_and_burial(tmp_path):
    (tmp_path / "places.toml").write_text(
        """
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
    assert p["delta"]["channels"] == "channel"
    assert p["delta"]["pools"] == {"franks_tract": "flooded-island", "liberty": "tidal-wetland"}
    # 3.15576 cm a year is 1e-9 m/s.
    assert abs(p["delta"]["burial"]["accretion_m_s"] - 1e-9) < 1e-15
    assert p["delta"]["burial"]["mixed_m"] == 0.1


def test_a_region_without_places_publishes_none(tmp_path):
    assert places_json(tmp_path) is None
