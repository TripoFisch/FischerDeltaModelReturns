"""A proxy for channel shape must not also choose the discharge measurement site."""

import json
from pathlib import Path

import tomllib
from fdmr_runner import ledger, overlays
from fdmr_runner.region import load_region

REGION = Path(__file__).resolve().parents[2] / "regions/sf-bay-delta"


def test_grl_uses_dwr_station_without_moving_the_survey(tmp_path, monkeypatch):
    region = load_region(REGION)
    (gauge,) = (g for g in region.gauges if g.flow_check_at_station)
    assert gauge.site == "GRL" and gauge.place_site == "11407150"
    axis = json.loads((REGION / "feather.json").read_bytes())
    # Partition the real axis at the archived element boundary.
    assert axis["gauges_m"]["GRL"] == 11335.6
    split = 12028.9
    points = list(zip(axis["coords"], axis["chainage_m"], strict=True))
    lines = [[p for p, x in points if x <= split], [p for p, x in points if x > split]]
    geo = {
        "elements": [
            {"start_m": 0, "end_m": split},
            {"start_m": split, "end_m": 20000},
        ],
        "lines": lines,
    }
    geom = tmp_path / "geometry"
    geom.mkdir()
    (geom / "feather.json").write_text(json.dumps(geo), encoding="utf8")
    monkeypatch.setattr(overlays, "model_lookups", lambda *_a, **_kw: [])
    pts = ledger.check_points(
        REGION, tmp_path, {"reaches": [{"id": "feather", "dims": 1}]}, None
    )
    assert [(p["site"], p["element"]) for p in pts] == [("GRL", 1)]
    forecast = tomllib.loads((REGION / "flood_stages.toml").read_text("utf8"))
    ref = next(
        i
        for group in forecast.values()
        if isinstance(group, list)
        for i in group
        if isinstance(i, dict) and i.get("id") == gauge.forecast["point"]
    )
    cfg = overlays.load(REGION)
    station = next(s for s in cfg["stations"] if s["site"] == gauge.site)
    assert (
        abs(ref["lon"] - station["lon"]) < 0.0002
        and abs(ref["lat"] - station["lat"]) < 0.0002
    )
    for group in (
        [],
        [station, station],
        [dict(station, source="usgs")],
        [dict(station, lat=40.0)],
    ):
        assert ledger._station_element(gauge, dict(cfg, stations=group), geo) is None
    assert ledger._station_element(gauge, cfg, dict(geo, lines=[])) is None
