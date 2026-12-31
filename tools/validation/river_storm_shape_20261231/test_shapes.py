"""Synthetic runoff, tied trajectories, geography and endpoint invariants."""
import numpy as np

from shapes import candidates, cross_check, linked, select
from traces import splice


def test_matched_shape_needs_no_future_and_keeps_ties():
    q = np.arange(228, dtype=float)
    raw = np.outer(np.arange(336), [1., 2., 1., 3., 2.])
    expected = [True, True, True, False, True]
    assert np.array_equal(select(raw, q), expected)
    raw[228:] = 45.
    assert np.array_equal(select(raw, q), expected)
    assert select(np.full_like(raw, 7.), q).all()


def test_spatial_support_has_no_member_year_link_or_partial_window_fill():
    a = np.full((258, 5), 30.)
    a[228:, 0] += 15.
    b = np.full((257, 3), 2.)
    data = {"CLUC1":a, "WLKC1":b}
    ends = {key:228 for key in data}
    assert linked("MRYC1") == []
    assert not cross_check("CLUC1", data, ends).any()
    b[228:] += 1.
    mask = cross_check("CLUC1", data, ends)
    assert mask[:24].all() and not mask[24:].any()
    b[228:] = 1.
    assert not cross_check("CLUC1", data, ends).any()


def test_hold_after_short_archive_and_no_spurious_change():
    control = np.full(336, 15.)
    raw = np.full((252, 40), 30.)
    raw[228:, 0] += 800.
    prior, stats = splice(control, 228, raw)
    row = dict(point="BDBC1", tracks=dict(daily=control.tolist(), **prior),
               cnrfc=control[:228].tolist(), ensemble=stats)
    out, support = candidates(row, {"BDBC1":raw}, {"BDBC1":228})
    assert support == [0,40,40]
    assert np.array_equal(out["same_river"], control)
    assert np.array_equal(out["trim"], control)
    assert np.array_equal(out["early_shape"][:228], control[:228])
    assert out["early_shape"][228:] == [35.]*108
    missing, support = candidates(row, {}, {})
    assert all(np.array_equal(track, control) for track in missing.values())
