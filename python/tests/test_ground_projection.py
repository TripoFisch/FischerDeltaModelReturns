"""Keep floodplain pixels and solver centres on the same longitude grid."""
from types import SimpleNamespace

import pytest

from fdmr_plugins.flooded import Block, KX, KY, ground, metres_per_lon


@pytest.mark.parametrize("latitude", [-31., 38.235, 52., 61.])
def test_declared_terrain_uses_source_scale_without_touching_fluxes(tmp_path, latitude):
    # Two rows are kept. A third fractional row is discarded by aggregation.
    south, north = latitude - 1.1 * 100 / KY, latitude + 1.1 * 100 / KY
    scale = metres_per_lon(latitude)
    east = 2 + 3.2 * 100 / scale
    cfg = f'[[area]]\nname="tract"\nbox=[2.0, {south}, {east}, {north}]\n'
    (tmp_path / 'ground.toml').write_text(cfg)
    block = Block(3, 2, 100., [0.] * 6, [.03] * 6, [(2, [(0, 0)], [1.])], 2., south, [])
    old = block.spec()
    dx = ground.raster_longitude_m(tmp_path, 'tract', block)
    assert dx == pytest.approx(scale)
    assert block.where(5, longitude_m=dx) == pytest.approx((2 + 250 / scale, south + 150 / KY))
    assert block.spec() == old
    assert block.where(5) == pytest.approx((2 + 250 / KX, south + 150 / KY))
    assert ground.raster_longitude_m(tmp_path, 'ordinary', block) == KX
    block.lon0 += .1
    assert ground.raster_longitude_m(tmp_path, 'tract', block) == KX


def test_legacy_pool_no_terrain_config(tmp_path):
    assert ground.raster_longitude_m(tmp_path, 'other', SimpleNamespace()) == KX
