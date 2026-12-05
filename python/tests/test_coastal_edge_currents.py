"""Conservative local exchange, including flows hidden by segment cancellation."""
from types import SimpleNamespace

import numpy as np
import pytest

pytest.importorskip("scipy")

from fdmr_plugins.fvcom.correct import match_crossings  # noqa: E402
from fdmr_plugins.fvcom.flux import edge_flux, edge_normals  # noqa: E402
from fdmr_plugins.meshjoin import boundary_edges  # noqa: E402
from fdmr_runner.coast import bay_edge_flows, match_bay_crossings  # noqa: E402


def rectangle(xs):
    x, y = np.meshgrid(xs, [0., 1., 2.])
    n = len(xs)
    triangles = []
    for j in range(2):
        for i in range(n - 1):
            a = j*n + i
            triangles.extend([[a, a+1, a+n+1], [a, a+n+1, a+n]])
    return SimpleNamespace(x=x.ravel(), y=y.ravel(), tri=np.array(triangles), depth=np.full(x.size, 2.))


def joined_water():
    b, m = rectangle([-1., 0.]), rectangle([0., 1., 2., 3.])
    p = dict(x=b.x, y=b.y, triangles=b.tri, depth_m=b.depth, join=[[1, 3], [3, 5]])
    m.join = np.array([[0, 4], [4, 8]])
    m.open = np.array([[3, 7], [7, 11]])
    donor = {0: dict(u=1-b.y, v=np.zeros(len(b.x)), level=np.full(len(b.x), .5))}
    u, v = m.y-1, np.zeros(len(m.x))
    data = {0: dict(u=u, v=v, level=np.full(len(m.x), -.25),
                   u_views=np.stack([u+.2, u-.2]), v_views=np.stack([v+.3, v-.3]))}
    return p, m, data, donor


def test_opposite_local_transfers_cannot_cancel_inside_a_balanced_segment():
    p, m, data, donor = joined_water()
    td, q = bay_edge_flows(p, m, donor)
    np.testing.assert_allclose(q, [[1.25, -1.25]])
    # Both models' total is already zero, but their two local transfers oppose.
    old = match_crossings(m, m.join.tolist(), m.open.tolist(), np.array([[0., 1.]]),
                          data, td, td, q.sum(axis=1, keepdims=True), seg=np.zeros(2, int))
    np.testing.assert_array_equal(old['data'][0]['u'], data[0]['u'])
    candidate = match_bay_crossings(p, m, data, donor, td)
    np.testing.assert_allclose(candidate['after'], q, atol=2e-7)
    assert candidate['method'] == 'shared-edge-discharge-v1'
    np.testing.assert_array_equal(data[0]['u'], m.y-1)
    assert np.isfinite(candidate['data'][0]['u']).all()
    # Each depth view receives the same barotropic change; existing shear stays.
    changed = candidate['data'][0]
    np.testing.assert_allclose(changed['u_views']-changed['u'], [[.2]*12, [-.2]*12], atol=1e-7)
    np.testing.assert_allclose(changed['v_views']-changed['v'], [[.3]*12, [-.3]*12], atol=1e-7)
    # The distinct water levels change the required speed, not the discharge.
    assert changed['u'][m.join[0]].mean() == pytest.approx(1.25/1.75, abs=1e-7)


def test_edge_correction_conserves_total_and_adds_no_shore_flux():
    p, m, data, donor = joined_water()
    donor[0]['u'] += .4  # nonzero net transport must drain through open sea
    out = match_bay_crossings(p, m, data, donor, np.array([0]))
    changed = out['data'][0]
    boundary = boundary_edges(m.tri)
    normals = edge_normals(m, boundary.tolist())
    delta = edge_flux(m, normals, changed['u']-data[0]['u'], changed['v']-data[0]['v'], data[0]['level'])
    assert delta.sum() == pytest.approx(0., abs=1e-6)
    water = {tuple(sorted(e)) for e in np.vstack([m.join, m.open])}
    land = np.array([tuple(sorted(e)) not in water for e in boundary])
    np.testing.assert_allclose(delta[land], 0., atol=1e-7)
    assert len(np.flatnonzero(land)) > 0
    np.testing.assert_allclose(out['after'], out['target'], atol=2e-7)


def test_exact_mapping_survives_winding_and_reordering_but_rejects_nearest_edges():
    p, m, _, donor = joined_water()
    times, expected = bay_edge_flows(p, m, donor)
    p['join'] = [[5, 3], [3, 1]]
    p['triangles'] = np.asarray(p['triangles'])[:, ::-1]
    _, actual = bay_edge_flows(p, m, donor)
    np.testing.assert_array_equal(actual, expected)
    m.join = m.join[::-1, ::-1]
    _, actual = bay_edge_flows(p, m, donor)
    np.testing.assert_array_equal(actual, expected[:, ::-1])
    m.x = m.x+.001
    with pytest.raises(ValueError, match='exactly reciprocal'):
        bay_edge_flows(p, m, donor)
    assert times.tolist() == [0]


def test_incomplete_donor_or_unsupported_clock_cannot_be_silently_filled():
    p, m, data, donor = joined_water()
    with pytest.raises(ValueError, match='exceed shared donor support'):
        match_bay_crossings(p, m, data, donor, np.array([1]))
    donor[0]['u'][0] = np.nan
    with pytest.raises(ValueError, match='incomplete'):
        bay_edge_flows(p, m, donor)


@pytest.mark.parametrize('edges,reason', [([[1, 3], [3, 1]], 'duplicate'),
                                        ([[1, 3]], 'exactly reciprocal'),
                                        ([[1, 3], [4, 5]], 'exactly reciprocal')])
def test_duplicate_missing_and_foreign_donor_edges_are_rejected(edges, reason):
    p, m, _, donor = joined_water()
    p['join'] = edges
    with pytest.raises(ValueError, match=reason):
        bay_edge_flows(p, m, donor)


def test_dry_receiver_cannot_carry_nonzero_donor_discharge():
    p, m, data, donor = joined_water()
    data[0]['level'] = np.full(len(m.x), -3.)
    with pytest.raises(ValueError, match='dry crossing'):
        match_bay_crossings(p, m, data, donor, np.array([0]))


def test_dry_both_sides_have_zero_transfer_without_velocity_invention():
    p, m, data, donor = joined_water()
    donor[0]['level'] = np.full(len(p['x']), -3.)
    data[0]['level'] = np.full(len(m.x), -3.)
    out = match_bay_crossings(p, m, data, donor, np.array([0]))
    np.testing.assert_array_equal(out['target'], [[0., 0.]])
    np.testing.assert_array_equal(out['data'][0]['u'], data[0]['u'])
