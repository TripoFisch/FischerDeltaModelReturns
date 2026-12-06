"""Public selector, audit, continuation and scalar-independence API gates."""
import copy

import numpy as np
import pytest

NATIVE = pytest.importorskip("fdmr_py")
if not hasattr(NATIVE.Layered, "set_transport_scheme"):
    pytest.skip("requires isolated candidate native build", allow_module_level=True)


def channel(dispersion=0.):
    cell = ([-10., 10.], [10., 10.], [10., 50.], 20.)
    faces = [(-1, 0, 10., 90., -1, 1)]
    faces += [(i - 1, i, 20., 90., i - 1, i + 1) for i in range(1, 5)]
    faces += [(4, -2, 10., 90., 4, -1)]
    block = NATIVE.Layered([cell] * 5, faces, 2, layers=1, dispersion=dispersion)
    block.set_still(0., [], [1.])
    block.set_tracer([[v] for v in (0., .1, .2, .4, .6)])
    return block


def advance(block, reverse=False):
    bounds = [("level", .1, [], [1.]), ("level", -.1, [], [2.])]
    if reverse:
        bounds.reverse()
    return block.advance_transport(2., bounds, bounds, (0., 0.), (0., 0.), [[0.], [.6]], [[0.], [.6]])


def snapshot(block):
    return {name: copy.deepcopy(getattr(block, name)()) for name in
            ("areas", "levels", "salt_mass", "tracer_mass", "velocities", "flows", "transport_scheme", "transport_audit")}


def test_default_and_legacy_return_shapes_and_audit_are_unchanged():
    block = channel()
    assert block.transport_scheme() == "DonorCell"
    assert sum(sum(v.values()) for v in block.transport_audit().values()) == 0
    legacy = block.fork()
    bounds = [("level", .1, [], [1.]), ("level", -.1, [], [2.])]
    report = block.advance_transport(2., bounds, bounds, (0., 0.), (0., 0.), [[0.], [0.]], [[0.], [0.]])
    old = legacy.advance(2., bounds, bounds, (0., 0.), (0., 0.))
    assert len(report) == 4 and len(old) == 3
    np.testing.assert_array_equal(np.asarray(report[2])[:, :4], old[2])
    for name in ("areas", "salt_mass", "velocities", "flows"):
        np.testing.assert_array_equal(getattr(block, name)(), getattr(legacy, name)())
    assert sum(sum(v.values()) for v in block.transport_audit().values()) == 0


def test_selector_validation_audit_partition_and_saved_state():
    block = channel()
    block.set_transport_scheme("LimitedLinearMinmod")
    report = advance(block)
    audit = block.transport_audit()
    assert audit["dye"]["reconstructed"] > 0
    for scalar in ("salt", "dye"):
        assert len(audit[scalar]) == 10
        assert sum(audit[scalar].values()) == report[0] * 5
        assert audit[scalar]["port_fallback"] == report[0] * 2
    before = snapshot(block)
    for value in ("", "donor_cell", "MINMOD", None):
        with pytest.raises((ValueError, TypeError)):
            block.set_transport_scheme(value)
        assert snapshot(block) == before
    with pytest.raises(ValueError):
        block.advance(-1., [], [], (0., 0.), (0., 0.))
    assert block.transport_audit() == audit
    block.save()
    block.set_transport_scheme("DonorCell")
    assert block.transport_audit() == audit  # Last successful advance remains explicit.
    advance(block, True)
    block.restore()
    assert snapshot(block) == before


def test_fork_preserves_selector_audit_and_moving_continuation():
    block = channel()
    block.set_transport_scheme("LimitedLinearMinmod")
    advance(block)
    fork = block.fork()
    assert snapshot(fork) == snapshot(block)
    with pytest.raises(ValueError):
        fork.restore()
    for reverse in (True, False, True):
        assert advance(block, reverse) == advance(fork, reverse)
        assert snapshot(block) == snapshot(fork)


def test_dispersion_fallback_matches_default_state_and_full_port_ledgers():
    baseline = channel(dispersion=2.)
    candidate = baseline.fork()
    candidate.set_transport_scheme("LimitedLinearMinmod")
    for reverse in (False, True):
        a, b = advance(baseline, reverse), advance(candidate, reverse)
        assert a == b
        for name in ("areas", "salt_mass", "tracer_mass", "velocities", "flows"):
            np.testing.assert_array_equal(getattr(baseline, name)(), getattr(candidate, name)())
        for audit in candidate.transport_audit().values():
            assert audit["dispersion_fallback"] == b[0] * 5
            assert sum(audit.values()) == audit["dispersion_fallback"]


def test_dye_does_not_change_salt_or_carrier_with_candidate():
    a = channel()
    a.set_transport_scheme("LimitedLinearMinmod")
    b = a.fork()
    b.set_tracer([[1e6], [0.], [0.], [2e6], [0.]])
    for reverse in (False, True, False):
        ra, rb = advance(a, reverse), advance(b, reverse)
        np.testing.assert_array_equal(np.asarray(ra[3])[..., :4], np.asarray(rb[3])[..., :4])
        for name in ("areas", "salt_mass", "velocities", "flows"):
            np.testing.assert_array_equal(getattr(a, name)(), getattr(b, name)())
        assert a.transport_audit()["salt"] == b.transport_audit()["salt"]
