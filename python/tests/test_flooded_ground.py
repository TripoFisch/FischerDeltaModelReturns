"""The ground beside the water as a flooded-area block (#125): banks and
their crests found on the ground, and the block in a network."""

import numpy as np

from fdmr_plugins import flooded, tidal_network
from fdmr_plugins.flooded import ground as ground_mod

N = 200  # ground cells a side, about 11 m each


def synthetic():
    """Low ground (0 m) ringed by a levee (5 m), lowered to a weir (1.5 m)
    for a stretch of its east side; a river beyond the east levee, its water
    at -0.5 m; higher ground (3 m) everywhere else. Its channel runs north to
    south along the river from node 10 to node 20."""
    dlon, dlat = flooded.square_cells(0.0001)
    z = np.full((N, N), 3.0)
    z[47:154, 47:154] = 5.0  # the levee ring and, inside it, ...
    z[50:150, 50:150] = 0.0  # ... the low ground
    z[47:154, 154:160] = 5.0  # the levee runs on to the river
    z[160:175] = 3.0
    z[:, 160:175] = -0.5  # the river's water
    z[90:110, 150:160] = 1.5  # the weir: the east levee lowered
    west, north = -121.5, 38.3
    g = flooded.Ground(z, west, north, dlon, dlat)
    lon = west + (167 + 0.5) * dlon
    line = [(lon, north - 5 * dlat), (lon, north - 195 * dlat)]
    channels = [{"line": line, "half_width": 80.0, "up": 10, "down": 20}]
    seed = (west + 100 * dlon, north - 100 * dlat)
    return g, channels, seed


def test_banks_are_found_on_the_ground_with_their_crests():
    g, channels, seed = synthetic()
    river = flooded.river_cells(g, channels)
    area = flooded.area_from_seed(g, river, seed, 2.0)
    assert area[100, 100] and not area[48, 100] and not area[100, 167]
    b = flooded.ground_block(g, area, channels, 100.0, 0.035, name="test")
    crests = [c for _, _, cs in b.breaches for c in cs]
    # The weir's faces cross at its crest; every other bank face at the levee's.
    assert any(1.4 <= c <= 1.6 for c in crests), crests
    assert all(1.4 <= c <= 1.6 or c >= 4.9 for c in crests), crests
    # Only faces near the river open (none on the far, west side); each takes
    # the channel's nearer end.
    assert {n for n, _, _ in b.breaches} <= {10, 20}
    for _, faces, _ in b.breaches:
        for c, side in faces:
            assert side != flooded.WEST and c % b.nx >= b.nx // 2
    # The block's ground is the low ground's.
    beds = np.array(b.bed, float)
    assert np.nanmax(beds) < 1.6 and np.nanmin(beds) > -0.1


def test_a_built_block_reads_back_as_written(tmp_path):
    g, channels, seed = synthetic()
    area = {"name": "test", "seed": list(seed), "top": 2.0, "dx": 100.0, "manning": 0.035}
    b = ground_mod.build_area(area, channels, g)
    (tmp_path / "ground").mkdir()
    (tmp_path / "ground.toml").write_text('[[area]]\nname = "test"\n', encoding="utf-8")
    import json
    (tmp_path / "ground" / "test.json").write_text(json.dumps(ground_mod.block_json(b, area)), encoding="utf-8")
    (name, back), = ground_mod.load(tmp_path)
    assert name == "test" and back.nx == b.nx and back.ny == b.ny
    assert [n for n, _, _ in back.breaches] == [n for n, _, _ in b.breaches]
    assert np.allclose(np.nan_to_num(np.array(back.bed, float), nan=-99), np.nan_to_num(np.array(b.bed, float), nan=-99), atol=1e-3)


def _channel(levels=(-6.0, 6.0)):
    z = [levels[0], levels[1]]
    sec = (z, [60.0, 60.0], [60.0, 72.0])
    return (0, 1, 2000.0, 0.03, [sec] * 5)


def test_ground_in_a_network_floods_only_over_its_bank():
    g, channels, seed = synthetic()
    area = {"name": "test", "seed": list(seed), "top": 2.0, "dx": 100.0, "manning": 0.035}
    block = ground_mod.build_area(area, channels, g)
    net = tidal_network.Network(2, [_channel()], [], [], [10, 20], [1], [], [])
    steps, dt = 96, 300.0
    level = [1.0] * 24 + [1.0 + 1.2 * min(1.0, k / 24) for k in range(72)]  # below the weir, then 0.7 m over it
    run = tidal_network.Run(0, dt, steps, 0.6, [(0, level), (1, level)], [], [],
                            ([1.0, 1.0], [([1.0] * 5, [0.0] * 5)], []))
    notes = tidal_network.add_ground(net, run, block, "test")
    assert any("faces on banks" in n for n in notes)
    _, _, e = tidal_network.simulate(net, run)
    k = len(block.breaches)
    held = np.array([r[k] for r in e])
    assert np.all(held[:24] == 0.0), "below its bank the ground stays dry"
    assert held[-1] > 1e5, held[-1]
    # It holds what came over: about the low ground's area times the level over it.
    area_m2 = np.isfinite(np.array(block.bed, float)).sum() * block.dx ** 2
    assert held[-1] < area_m2 * 2.2


def _ring(r0, r1, c0, c1, g):
    """A box of ground cells (rows r0..r1, columns c0..c1, inclusive) as a ring of (lon, lat) round their centres' span."""
    w, e = g.west + (c0 + 0.1) * g.dlon, g.west + (c1 + 0.9) * g.dlon
    n, s = g.north - (r0 + 0.1) * g.dlat, g.north - (r1 + 0.9) * g.dlat
    return [(w, n), (e, n), (e, s), (w, s), (w, n)]


def test_mapped_water_fills_its_outline_less_its_holes():
    g, _, _ = synthetic()
    outer, hole = _ring(10, 39, 10, 39, g), _ring(20, 29, 20, 29, g)
    m = flooded.water_mask(g, [[outer, hole]])
    assert m[10, 10] and m[39, 39] and m[15, 25] and not m[25, 25] and not m[9, 10] and not m[10, 40]
    assert m.sum() == 30 * 30 - 10 * 10


def test_only_the_water_reaching_the_network_is_its_own():
    g, channels, _ = synthetic()
    river = _ring(0, N - 1, 160, 174, g)
    ditch = _ring(60, 140, 55, 57, g)  # a ditch inside the tract, behind its levee
    mapped = flooded.water_mask(g, [[river], [ditch]])
    own = flooded.network_water(g, mapped, channels)
    assert own[100, 167] and not own[100, 56]


def schematic():
    """The synthetic tract, with the river's channel line drawn 150 m off its
    water, over the tract's own ground, as DWR's schematic lines lie in
    places; the river's water mapped where it is."""
    g, channels, seed = synthetic()
    lon = g.west + (140 + 0.5) * g.dlon  # inside the east levee, over the tract's low ground
    line = [(lon, g.north - 5 * g.dlat), (lon, g.north - 195 * g.dlat)]
    off = [{"line": line, "half_width": 30.0, "up": 10, "down": 20}]
    water = flooded.network_water(g, flooded.water_mask(g, [[_ring(0, N - 1, 160, 174, g)]]), off, near_m=250.0)
    return g, off, seed, water


def test_banks_from_mapped_water_stand_where_the_water_is():
    g, off, seed, water = schematic()
    area = flooded.area_from_seed(g, water, seed, 2.0)
    b = flooded.ground_block(g, area, off, 100.0, 0.035, name="test", water=water)
    crests = [c for _, _, cs in b.breaches for c in cs]
    assert crests and all(1.4 <= c <= 1.6 or c >= 4.9 for c in crests), crests
    assert any(1.4 <= c <= 1.6 for c in crests)
    assert "mapped water" in b.assumptions[1]


def test_a_schematic_line_over_the_tract_cuts_it_without_mapped_water():
    # The #125 rule takes the line's buffer for river: the tract is cut in two
    # along it, and the east part's banks are found on the tract's own ground.
    g, off, seed, _ = schematic()
    river = flooded.river_cells(g, off)
    area = flooded.area_from_seed(g, river, seed, 2.0)
    assert not area[100, 145], "the tract east of the line is not the seed's"


def test_square_cells_are_square_at_their_latitude():
    for lat in (38.0, 46.2, 51.9):
        dlon, dlat = flooded.square_cells(0.0001, lat)
        g = flooded.Ground(np.zeros((10, 10)), 4.0, lat + 0.0005, dlon, dlat)
        assert abs(dlon * g.kx - dlat * flooded.KY) < 1e-3 * dlat * flooded.KY


def test_a_tract_is_counted_once(tmp_path):
    """An area a tidal pool is made of (#163) is the pool's when the pools
    are on, and a ground block when they are off."""
    g, channels, seed = synthetic()
    import json
    (tmp_path / "ground").mkdir()
    for name in ("pooled", "other"):
        area = {"name": name, "seed": list(seed), "top": 2.0, "dx": 100.0, "manning": 0.035}
        b = ground_mod.build_area(area, channels, g)
        (tmp_path / "ground" / f"{name}.json").write_text(json.dumps(ground_mod.block_json(b, area)), encoding="utf-8")
    (tmp_path / "ground.toml").write_text('[[area]]\nname = "pooled"\n[[area]]\nname = "other"\n', encoding="utf-8")
    (tmp_path / "pools.toml").write_text('[pool.pooled]\nground = "ground/pooled.json"\n', encoding="utf-8")
    names = lambda blocks: [n for n, _ in blocks]  # noqa: E731
    assert names(ground_mod.load(tmp_path)) == ["pooled", "other"], "no dsm2.toml: no pools on"
    (tmp_path / "dsm2.toml").write_text('# tidal_pools = "pools.toml"\n', encoding="utf-8")
    assert names(ground_mod.load(tmp_path)) == ["pooled", "other"]
    (tmp_path / "dsm2.toml").write_text('tidal_pools = "pools.toml"\n', encoding="utf-8")
    assert names(ground_mod.load(tmp_path)) == ["other"]
    assert names(ground_mod.load(tmp_path, None)) == ["pooled", "other"]
    assert names(ground_mod.load(tmp_path, tmp_path / "pools.toml")) == ["other"]


def test_levee_works_set_crests_from_their_date(tmp_path):
    """A levee work (#164) sets the crests of the bank faces nearest its point,
    as many as its length spans, from its date on; a later work overrides an
    earlier one on the same faces, and a work off the block's banks is an error."""
    import json
    from datetime import date

    import pytest

    g, channels, seed = synthetic()
    area = {"name": "tract", "seed": list(seed), "top": 2.0, "dx": 100.0, "manning": 0.035}
    b = ground_mod.build_area(area, channels, g)
    (tmp_path / "ground").mkdir()
    (tmp_path / "ground" / "tract.json").write_text(json.dumps(ground_mod.block_json(b, area)), encoding="utf-8")
    k, m, at = ground_mod.face_points(b)[0]
    (tmp_path / "ground.toml").write_text(
        '[[area]]\nname = "tract"\n'
        f'[[area.works]]\nwhat = "a breach"\nat = [{at[0]}, {at[1]}]\nlength_m = 100.0\ncrest_m = 0.5\nsince = 2023-11-11\nsource = "x"\n'
        f'[[area.works]]\nwhat = "its repair"\nat = [{at[0]}, {at[1]}]\nlength_m = 100.0\ncrest_m = 4.0\nsince = 2024-11-01\nsource = "y"\n',
        encoding="utf-8")
    crest = lambda on: dict(ground_mod.load(tmp_path, None, on))["tract"].breaches[k][2][m]  # noqa: E731
    lidar = b.breaches[k][2][m]
    assert crest(date(2023, 1, 1)) == pytest.approx(lidar), "before the works: the lidar's crest"
    assert crest(date(2024, 1, 15)) == 0.5, "the breach, once made"
    assert crest(date(2025, 1, 20)) == 4.0 and crest(None) == 4.0, "the repair overrides the breach"
    changed = [(kk, mm) for kk, mm, _ in ground_mod.face_points(b)
               if dict(ground_mod.load(tmp_path, None, date(2024, 1, 15)))["tract"].breaches[kk][2][mm] != b.breaches[kk][2][mm]]
    assert changed == [(k, m)], "one face for 100 m"
    far = [{"what": "w", "at": [at[0] + 1.0, at[1]], "length_m": 100.0, "crest_m": 1.0, "since": date(2024, 1, 1), "source": "z"}]
    with pytest.raises(ValueError, match="no bank face"):
        ground_mod.apply_works(b, far, None, "tract")
