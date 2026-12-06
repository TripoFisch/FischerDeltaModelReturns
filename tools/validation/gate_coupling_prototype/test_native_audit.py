"""Independent adversarial transport checks using only the native public API."""
import numpy as np
import pytest


NATIVE = pytest.importorskip("fdmr_py")
if not hasattr(NATIVE, "Layered") or not hasattr(NATIVE.Layered, "advance_transport"):
    pytest.skip("requires the newly built layered transport feature", allow_module_level=True)


def draining_cell(port_count, dispersion):
    cell = ([-10., 0., 10.], [10., 10., 10.], [10., 30., 50.], 1.)
    faces = [(0, -p - 1, 1., 90., -1, -1) for p in range(port_count)]
    block = NATIVE.Layered([cell], faces, port_count, layers=1, manning=0.,
                           interfacial=0., dispersion=dispersion)
    block.set_still(0., [], [1.])
    block.set_tracer([[.25]])
    return block


@pytest.mark.parametrize("port_count,rate,dispersion,expected_volume", [
    (1, 100000., 1., 0.), (4, 1000., 100., 60.),
])
def test_draining_and_fanout_donors_do_not_export_unheld_scalar(
        port_count, rate, dispersion, expected_volume):
    block = draining_cell(port_count, dispersion)
    legacy = block.fork()
    boundary = [("flow", -rate, [], [0.])] * port_count
    dye = [[0.]] * port_count
    substeps, _, total, layers = block.advance_transport(
        .01, boundary, boundary, (0., 0.), (0., 0.), dye, dye)
    assert substeps == 1
    total = np.asarray(total)
    np.testing.assert_allclose(np.asarray(layers).sum(axis=1), total, atol=1e-12, rtol=0)
    inventory = np.array([*block.totals(), np.sum(block.tracer_mass())])
    expected = np.array([100., 100., 25.]) + (total[:, 0::2] - total[:, 1::2]).sum(axis=0)
    np.testing.assert_allclose(inventory, expected, atol=1e-10, rtol=0)
    np.testing.assert_allclose(inventory, [expected_volume, 0., 0.], atol=1e-10, rtol=0)
    assert np.all(np.asarray(block.salt_mass()) >= 0)
    assert np.all(np.asarray(block.tracer_mass()) >= 0)
    _, _, legacy_ports = legacy.advance(.01, boundary, boundary, (0., 0.), (0., 0.))
    np.testing.assert_array_equal(np.asarray(legacy_ports), total[:, :4])
    np.testing.assert_array_equal(legacy.areas(), block.areas())
    np.testing.assert_array_equal(legacy.salt_mass(), block.salt_mass())


def mixed_channel():
    cell = ([-10., 0., 10.], [10., 10., 10.], [10., 30., 50.], 10.)
    faces = [(-1, 0, 5., 90., -1, 1), (0, 1, 10., 90., 0, 2),
             (1, 2, 10., 90., 1, 3), (2, -2, 5., 90., 2, -1)]
    block = NATIVE.Layered([cell] * 3, faces, 2, layers=2, manning=0.,
                           interfacial=.001, entrainment=.01, exchange=.005,
                           instability_exchange=.01, dispersion=20.)
    block.set_still(0., [-5.], [1., 4.])
    return block


def boundaries():
    return [("level", .1, [-5.], [1., 4.]), ("level", -.1, [-5.], [1., 4.])]


def test_dye_and_salt_share_all_horizontal_and_vertical_coefficients():
    block = mixed_channel()
    block.set_tracer([[.25, 1.]] * 3)
    start = np.array([*block.totals(), np.sum(block.tracer_mass())])
    report = block.advance_transport(2., boundaries(), boundaries(), (2., 0.), (2., 0.),
                                     [[.25, 1.]] * 2, [[.25, 1.]] * 2)
    ports = np.asarray(report[2])
    np.testing.assert_allclose(np.asarray(block.tracer_mass()),
                               .25 * np.asarray(block.salt_mass()), atol=1e-11, rtol=1e-13)
    np.testing.assert_allclose(ports[:, 4:6], .25 * ports[:, 2:4], atol=1e-11, rtol=1e-13)
    after = np.array([*block.totals(), np.sum(block.tracer_mass())])
    np.testing.assert_allclose(after - start, (ports[:, 0::2] - ports[:, 1::2]).sum(axis=0),
                               atol=1e-10, rtol=1e-12)


def test_constant_dye_and_passivity_under_mixing_and_reversal():
    block = mixed_channel()
    block.set_tracer([[.25, .25]] * 3)
    different_dye = block.fork()
    different_dye.set_tracer([[1., 0.], [0., 0.], [0., 2.]])
    for reverse in (False, True):
        bounds = boundaries()[::-1] if reverse else boundaries()
        block.advance_transport(2., bounds, bounds, (2., 0.), (2., 0.),
                                [[.25, .25]] * 2, [[.25, .25]] * 2)
        different_dye.advance_transport(2., bounds, bounds, (2., 0.), (2., 0.),
                                         [[0., 1.]] * 2, [[0., 1.]] * 2)
        np.testing.assert_allclose(block.tracer(), .25, atol=1e-13, rtol=0)
        for name in ("areas", "levels", "salt_mass", "velocities", "flows"):
            np.testing.assert_array_equal(getattr(block, name)(), getattr(different_dye, name)())


def test_native_checkpoint_preserves_moving_state_and_all_transfers():
    block = mixed_channel()
    block.set_tracer([[1., 0.], [0., 0.], [0., 0.]])
    bounds = boundaries()
    dye = [[0., 0.]] * 2
    block.advance_transport(2., bounds, bounds, (0., 0.), (0., 0.), dye, dye)
    assert np.max(np.abs(block.velocities())) > 0
    clone = block.fork()
    block.save()
    expected = block.advance_transport(2., bounds[::-1], bounds[::-1], (0., 0.), (0., 0.), dye, dye)
    actual = clone.advance_transport(2., bounds[::-1], bounds[::-1], (0., 0.), (0., 0.), dye, dye)
    assert expected == actual
    block.restore()
    repeated = block.advance_transport(2., bounds[::-1], bounds[::-1], (0., 0.), (0., 0.), dye, dye)
    assert expected == repeated
    for name in ("areas", "levels", "salt_mass", "tracer_mass", "velocities", "flows"):
        np.testing.assert_array_equal(getattr(block, name)(), getattr(clone, name)())


def test_python_boundary_validation_precedes_any_native_mutation():
    block = mixed_channel()
    block.set_tracer([[1., 0.], [0., 0.], [0., 0.]])
    bounds = boundaries()
    block.advance_transport(2., bounds, bounds, (0., 0.), (0., 0.), [[0., 0.]] * 2, [[0., 0.]] * 2)
    names = ("areas", "levels", "salt_mass", "tracer_mass", "velocities", "flows")
    before = {name: np.asarray(getattr(block, name)()) for name in names}

    def unchanged():
        for name in names:
            np.testing.assert_array_equal(getattr(block, name)(), before[name])

    for bad in ([[-1., 0.], [0., 0.]], [[np.nan, 0.], [0., 0.]],
                [[0., 0.]], [[0.], [0.]]):
        for at_start in (False, True):
            good = [[0., 0.]] * 2
            with pytest.raises(ValueError):
                block.advance_transport(2., bounds, bounds, (0., 0.), (0., 0.),
                                         bad if at_start else good, good if at_start else bad)
            unchanged()
    for dt in (-1., np.nan, np.inf):
        with pytest.raises(ValueError):
            block.advance(dt, bounds, bounds, (0., 0.), (0., 0.))
        unchanged()
    for bad in (bounds[:1], [("flow", 1., [], [])] * 2,
                [("closed", 0., [], [0.])] * 2,
                [("level", 0., [1.], [-1., 0.])] * 2):
        with pytest.raises(ValueError):
            block.advance(2., bad, bad, (0., 0.), (0., 0.))
        unchanged()


def test_python_constructor_refuses_nonfinite_geometry_and_invalid_courant():
    face = [(0, -1, 1., 90., -1, -1)]
    for length in (0., -1., np.nan, np.inf):
        cell = ([-10., 0., 10.], [10., 10., 10.], [10., 30., 50.], length)
        with pytest.raises(ValueError):
            NATIVE.Layered([cell], face, 1, layers=1)
    cell = ([-10., 0., 10.], [10., 10., 10.], [10., 30., 50.], 1.)
    for courant in (0., -.1, 1.1, np.nan, np.inf):
        with pytest.raises(ValueError):
            NATIVE.Layered([cell], face, 1, layers=1, courant=courant)
