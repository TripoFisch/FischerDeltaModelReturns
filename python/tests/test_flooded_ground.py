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
