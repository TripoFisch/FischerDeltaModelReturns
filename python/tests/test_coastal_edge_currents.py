"""Conservative local exchange, including flows hidden by segment cancellation."""
from types import SimpleNamespace

import numpy as np
import pytest

pytest.importorskip("scipy")

from fdmr_plugins.fvcom.correct import match_crossings  # noqa: E402
from fdmr_plugins.fvcom.flux import edge_flux, edge_normals  # noqa: E402
from fdmr_plugins.meshjoin import boundary_edges  # noqa: E402
from fdmr_runner.coast import bay_edge_flows, match_bay_crossings, match_bay_sections  # noqa: E402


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
    production = match_bay_sections(p, m, data, donor, td, 15000.)
    np.testing.assert_array_equal(production['data'][0]['u'], old['data'][0]['u'])
    np.testing.assert_array_equal(production['after'], old['after'])
    assert production['method'] == 'section-discharge-v1'
    assert len(production['active']) == 1  # two shared edges, one constrained total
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


@pytest.mark.parametrize('correction', [match_bay_crossings, match_bay_sections])
def test_incomplete_donor_or_unsupported_clock_cannot_be_silently_filled(correction):
    p, m, data, donor = joined_water()
    with pytest.raises(ValueError, match='exceed shared donor support'):
        correction(p, m, data, donor, np.array([1]))
    donor[0]['u'][0] = np.nan
    with pytest.raises(ValueError, match='incomplete'):
        correction(p, m, data, donor, np.array([0]))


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


@pytest.mark.parametrize('times', [[0, 0], [1, 0], [float('nan')], [float('inf')], [.5], [[0]]])
@pytest.mark.parametrize('correction', [match_bay_crossings, match_bay_sections])
def test_requested_clock_must_be_finite_unique_ordered_integer_seconds(times, correction):
    p, m, data, donor = joined_water()
    with pytest.raises(ValueError, match='finite increasing unique integer'):
        correction(p, m, data, donor, np.array(times))


@pytest.mark.parametrize('correction', [match_bay_crossings, match_bay_sections])
def test_interior_donor_gap_and_unrequested_coast_tail_are_rejected(correction):
    p, m, data, donor = joined_water()
    donor[7200] = donor[0]
    data[3600] = data[0]
    with pytest.raises(ValueError, match='actual donor field'):
        correction(p, m, data, donor, np.array([0, 3600]))
    with pytest.raises(ValueError, match='exactly the requested coastal fields'):
        correction(p, m, data, donor, np.array([0]))
    donor[3600] = donor[0]
    out = correction(p, m, data, donor, np.array([0, 3600]))
    assert out['support']['hours'] == 2
    assert out['support']['donor_hours'] == 3
    assert out['support']['interpolated_donor_hours'] == 0


@pytest.mark.parametrize('time', [.5, float('nan'), float('inf')])
def test_donor_clock_cannot_be_rounded_or_nonfinite(time):
    p, m, _, donor = joined_water()
    with pytest.raises(ValueError, match='finite integer donor times'):
        bay_edge_flows(p, m, {time: donor[0]})


@pytest.mark.parametrize('length', [0., -1., float('nan'), float('inf')])
def test_production_section_length_must_be_finite_and_positive(length):
    p, m, data, donor = joined_water()
    with pytest.raises(ValueError, match='section length'):
        match_bay_sections(p, m, data, donor, np.array([0]), length)


def test_production_section_wrapper_rejects_nearest_edge_fallback():
    p, m, data, donor = joined_water()
    m.x = m.x+.001
    with pytest.raises(ValueError, match='exactly reciprocal'):
        match_bay_sections(p, m, data, donor, np.array([0]))


def main_fixture(monkeypatch, tmp_path):
    from fdmr_runner import coast

    p, m, data, donor = joined_water()
    donor[0]['u'] += .4  # production section correction must change the raw field
    p['id'] = 'bay'
    m.lon, m.lat = m.x.copy(), m.y.copy()
    cfg = dict(ofs='test', cycles=[0], forecast_hours=1, reach='coast',
               output_every_h=1, join=dict(partner='bay'))
    monkeypatch.setattr(coast, 'load', lambda _: cfg)
    monkeypatch.setattr(coast.noaa_ofs, 'latest_cycle', lambda *a: 0)
    monkeypatch.setattr(coast, 'prepare_grid', lambda *a: None)
    monkeypatch.setattr(coast, 'partner', lambda *a: p)
    monkeypatch.setattr(coast.mesh, 'build', lambda *a: m)
    monkeypatch.setattr(coast.mesh, 'edges', lambda *a: {})
    box = tmp_path / 'box.npz'
    np.savez(box, u=np.zeros(1))
    monkeypatch.setattr(coast, 'gather', lambda *a: ({0: box}, 0, 0))
    monkeypatch.setattr(coast.fields, 'on_mesh', lambda *a: data[0])
    monkeypatch.setattr(coast.fields, 'between', lambda *a: data)
    monkeypatch.setattr(coast, 'partner_fields', lambda *a: donor)
    monkeypatch.setattr(coast, 'overlap', lambda *a: {})
    published = []
    monkeypatch.setattr(coast, 'publish', lambda *a, **k: published.append(k))
    return coast, cfg, published, [str(tmp_path), str(tmp_path),
                                  '--bay', str(tmp_path), '--publish', str(tmp_path / 'published')]


def test_join_failure_cannot_reach_publication(monkeypatch, tmp_path):
    coast, _, published, args = main_fixture(monkeypatch, tmp_path)
    def fail(*args):
        raise ValueError('missing donor hour')
    monkeypatch.setattr(coast, 'match_bay_sections', fail)
    with pytest.raises(RuntimeError, match='required coastal join failed: missing donor hour'):
        coast.main(args)
    assert not published


def test_declared_partner_cannot_be_omitted(monkeypatch, tmp_path):
    coast, _, published, args = main_fixture(monkeypatch, tmp_path)
    monkeypatch.setattr(coast, 'partner', lambda *a: None)
    with pytest.raises(ValueError, match='requires published partner'):
        coast.main(args)
    assert not published


def test_unjoined_configuration_can_still_prepare_standalone_water(monkeypatch, tmp_path):
    coast, cfg, published, args = main_fixture(monkeypatch, tmp_path)
    cfg.pop('join')
    monkeypatch.setattr(coast, 'partner', lambda *a: None)
    monkeypatch.setattr(coast, 'gather', lambda *a: ({}, 0, 0))
    assert coast.main(args) == 1  # no boxes, rather than a required-partner error
    assert not published


def test_configured_join_does_not_block_unpublished_archive_maintenance(monkeypatch, tmp_path):
    coast, _, published, args = main_fixture(monkeypatch, tmp_path)
    monkeypatch.setattr(coast, 'gather', lambda *a: ({}, 0, 0))
    assert coast.main(args[:2]) == 1  # no publish/partner requested; raw maintenance remains available
    assert not published


@pytest.mark.parametrize('overlap_fails', [True, False])
def test_optional_quality_failure_preserves_valid_physical_publication(monkeypatch, tmp_path, overlap_fails):
    import sys
    from fdmr_plugins.fvcom import correct

    coast, _, published, args = main_fixture(monkeypatch, tmp_path)
    def fail(*args):
        raise ValueError('optional quality unavailable')
    def source_overlap(m, p, hours, donor, now):
        np.testing.assert_array_equal(hours[0]['u'], m.y-1)  # must be read before correction
        if overlap_fails:
            fail()
        return {'source_checked': True}
    monkeypatch.setattr(coast, 'overlap', source_overlap)
    monkeypatch.setattr(correct, 'seam', fail)
    monkeypatch.setattr(correct, 'tidal_mean', lambda a, _: a)  # summary only; physical solve remains real
    def capture(*args, **kwargs):
        assert not np.array_equal(args[4][0]['u'], args[2].y-1), 'fixture must distinguish raw from corrected current'
        published.append(kwargs)
        return tmp_path
    monkeypatch.setattr(coast, 'publish', capture)
    monkeypatch.setitem(sys.modules, 'resource', SimpleNamespace(RUSAGE_SELF=0,
                        getrusage=lambda _: SimpleNamespace(ru_maxrss=0)))
    assert coast.main(args) == 0
    extras = published[0]['extras']
    assert extras['join_correction']['method'] == 'section-discharge-v1'
    assert extras['join_correction']['edge_count'] == 2
    assert extras['join_correction']['crossing_count'] == 1
    assert len(extras['join_correction']['crossings']) == 1
    assert extras['join_correction']['support']['hours'] == 1
    expected = {'join overlap check', 'quality seam'} if overlap_fails else {'quality seam'}
    assert {p['step'] for p in extras['problems']} == expected
    if not overlap_fails:
        assert extras['overlap'] == {'source_checked': True}
