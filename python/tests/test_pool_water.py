"""Pools' mapped water as points (fdmr_runner.pool_water)."""

import math

import pytest

from fdmr_runner import pool_water


def square(x0, y0, d):
    return [(x0, y0), (x0 + d, y0), (x0 + d, y0 + d), (x0, y0 + d), (x0, y0)]


def test_points_fill_the_water_and_leave_out_its_islands():
    # A 0.02-degree square of water at the equator (about 2.2 km a side) with
    # an island in its middle; the island's ring is just another set of edges.
    lake, island = square(0.0, 0.0, 0.02), square(0.008, 0.008, 0.004)
    pts, area = pool_water.points([lake, island], spacing_m=50.0, max_points=10_000)
    side = 0.02 * pool_water.M_PER_DEG
    hole = 0.004 * pool_water.M_PER_DEG
    assert math.isclose(area, side**2 - hole**2, rel_tol=0.03)
    assert not any(0.008 < x < 0.012 and 0.008 < y < 0.012 for x, y in pts)
    assert all(0 < x < 0.02 and 0 < y < 0.02 for x, y in pts)


def test_a_relations_loose_pieces_bound_the_same_area_as_its_rings():
    # A multipolygon's outer ring mapped as two ways, unjoined: odd crossings still hold.
    ring = square(0.0, 0.0, 0.01)
    a, b = ring[:3], ring[2:]
    assert pool_water.inside(0.005, 0.005, [a, b]) and not pool_water.inside(0.015, 0.005, [a, b])


def test_many_points_are_thinned_evenly_to_the_limit():
    pts, _ = pool_water.points([square(0.0, 0.0, 0.02)], spacing_m=20.0, max_points=500)
    assert len(pts) == 500
    xs = sorted(x for x, _ in pts)
    assert xs[0] < 0.002 and xs[-1] > 0.018  # spread over the whole lake, not one corner


def test_an_outline_is_simplified_within_its_tolerance():
    # A square's sides wobble by 1 m; simplified at 15 m only its four corners
    # stay (and the first again, closing the ring),
    # and a point 50 m off a side is kept.
    from fdmr_runner.pool_water import simplify

    m = 1 / 111_000  # about a metre in degrees
    side = [(-121.6 + i * 10 * m, 38.0 + (0.5 if i % 2 else 0) * m) for i in range(11)]
    ring = side + [(-121.6 + 100 * m, 38.0 + 100 * m), (-121.6, 38.0 + 100 * m), side[0]]
    out = simplify(ring)
    assert len(out) == 5 and out[0] == out[-1] == [round(ring[0][0], 5), round(ring[0][1], 5)]
    bump = side[:5] + [(-121.6 + 50 * m, 38.0 + 50 * m)] + side[5:] + ring[11:]
    assert [round(bump[5][0], 5), round(bump[5][1], 5)] in simplify(bump)


def test_beds_from_soundings():
    """Measured soundings set each wet cell's bed: a cell's bins weighted
    by their soundings, an unsounded wet cell its nearest sounded one's."""
    from fdmr_plugins import flooded

    dx = 100.0
    nx, ny, lon0, lat0 = 3, 1, -121.6, 38.0
    wet = [True, True, True]
    at = lambda i: lon0 + (i + 0.5) * dx / flooded.KX  # noqa: E731
    lat = lat0 + 0.5 * dx / flooded.KY
    bins = [(at(0), lat, -2.0, 1), (at(0), lat, -1.0, 3), (at(1), lat, -3.0, 2)]
    bed, filled = flooded.beds_from_soundings(nx, ny, dx, lon0, lat0, wet, bins)
    assert bed[0] == pytest.approx(-1.25)
    assert bed[1] == pytest.approx(-3.0)
    assert bed[2] == pytest.approx(-3.0)  # unsounded: its nearest sounded cell's
    assert filled == 1


def test_cover_from_bins():
    """A cell's cover is its bins' pixel-weighted mean; land stays bare, and
    a wet cell no bin reaches is counted and taken bare."""
    from fdmr_plugins import flooded

    dx = 100.0
    nx, ny, lon0, lat0 = 3, 1, -121.6, 38.0
    wet = [True, True, False]
    at = lambda i: lon0 + (i + 0.5) * dx / flooded.KX  # noqa: E731
    lat = lat0 + 0.5 * dx / flooded.KY
    bins = [(at(0), lat, 1.0, 100), (at(0), lat, 0.0, 300), (at(2), lat, 1.0, 50)]
    cover, unmapped = flooded.cover_from_bins(nx, ny, dx, lon0, lat0, wet, bins)
    assert cover == [pytest.approx(0.25), 0.0, 0.0]
    assert unmapped == 1


def test_wind_series_turns_a_bearing_into_the_way_the_wind_blows():
    """A wind from the west (270 degrees) blows east; readings are averaged
    as vectors over each hour, and steps between hours are interpolated."""
    from fdmr_plugins import flooded

    t0 = 1_625_097_600  # 2021-07-01 00:00 UTC
    times = [t0 + 600, t0 + 1800, t0 + 3600 + 1800]
    east, north, covered, hours = flooded.wind_series(times, [4.0, 6.0, 8.0], [270.0, 270.0, 0.0], t0, 1200.0, 6)
    assert east[1] == pytest.approx(5.0) and north[1] == pytest.approx(0.0, abs=1e-12)  # at the first hour's middle
    assert north[4] == pytest.approx(-8.0) and east[4] == pytest.approx(0.0, abs=1e-12)  # from the north: southward
    assert east[2] == pytest.approx(5.0 * 2 / 3) and north[2] == pytest.approx(-8.0 / 3)  # a third of the way on
    assert (covered, hours) == (2, 2)


def test_cells_outline_a_block_and_close_a_surveys_gaps():
    m = 1 / pool_water.M_PER_DEG
    # A 3 x 2 block of 100 m cells with its middle top cell missing: one ring, a notch.
    cells = [(i * 100 * m, j * 100 * m) for i in range(3) for j in range(2) if (i, j) != (1, 1)]
    (ring,) = pool_water.cells_outline(cells, 100.0)
    pts, area = pool_water.points([ring], spacing_m=10.0, max_points=10_000)
    assert area == pytest.approx(5 * 100 * 100, rel=0.05)
    # Survey bins off their grid by up to a quarter bin leave slivers between them; closing fills them.
    jitter = [((i + (0.25 if i % 2 else -0.2)) * 50 * m, j * 50 * m) for i in range(6) for j in range(4)]
    assert len(pool_water.cells_outline(jitter, 50.0)) > 1
    (closed,) = pool_water.cells_outline(jitter, 50.0, close=3)
    _, area = pool_water.points([closed], spacing_m=5.0, max_points=100_000)
    assert area == pytest.approx(24 * 50 * 50, rel=0.12)


def test_little_franks_tract_is_drawn_on_its_survey():
    import json
    from pathlib import Path

    d = json.loads((Path(__file__).resolve().parents[2] / "regions" / "sf-bay-delta" / "pool_water.json").read_text(encoding="utf-8"))
    p = d["pools"]["little_franks_tract"]
    assert "LittleFranksTract" in p["source"] and len(p["outline"]) == 1
    # DWR's table: 286.141 acres at 0 ft NAVD88 (1.158 km2); the survey's sounded water about that.
    assert 1.05e6 < p["area_m2"] < 1.2e6
