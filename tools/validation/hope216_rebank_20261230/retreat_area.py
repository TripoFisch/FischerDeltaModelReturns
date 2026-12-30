"""Conserve each formerly wet patch's projected area when testing other orders."""

import numpy as np
from scipy.ndimage import distance_transform_edt, find_objects, label


def fill(scores, wanted):
    """Earliest ranks fill first, ties get an equal share of remaining area."""
    if (
        scores.ndim != 1
        or not np.isfinite(scores).all()
        or not np.isfinite(wanted)
        or not 0 <= wanted <= len(scores)
    ):
        raise ValueError("Expected a finite rank and a valid area")
    if not scores.size:
        return np.empty(0, float)
    levels, index, counts = np.unique(scores, return_inverse=True, return_counts=True)
    allocation = np.clip((wanted - (np.cumsum(counts) - counts)) / counts, 0.0, 1.0)
    response = allocation[index]
    if abs(response.sum() - wanted) > 1.0e-8:
        raise ArithmeticError("Area changed during ordering")
    return response


def recede(fraction, observed, water, remaining_m3, pitch_m):
    """Redistribute area only inside four-connected, previously wet observations.

    The hydraulic volume stays outside this calculation. We report the diagnostic
    equivalent mean thickness and every unsupported optical addition explicitly.
    """
    if (
        fraction.ndim != 2
        or observed.shape != fraction.shape
        or water.shape != fraction.shape
    ):
        raise ValueError("Expected matching rasters")
    if observed.dtype != bool or water.dtype != bool:
        raise ValueError("Observation and coverage masks must be boolean")
    if not np.isfinite(fraction).all() or np.min(fraction) < 0 or np.max(fraction) > 1:
        raise ValueError("Coverage must be bounded")
    if (
        not np.isfinite([remaining_m3, pitch_m]).all()
        or remaining_m3 < 0
        or pitch_m <= 0
    ):
        raise ValueError("Invalid volume or spacing")
    cells = pitch_m**2
    formerly = water & observed
    dry = observed & ~water
    backed = float(fraction.sum()) * cells
    projection_depth = remaining_m3 / backed if backed else None
    result = {k: fraction.astype(float).copy() for k in ("uniform", "center", "margin")}
    ids, n = label(formerly)
    ranks = (
        distance_transform_edt(~dry) if dry.any() else np.zeros_like(fraction, float)
    )
    different = 0
    maximum = 0.0
    for index, box in enumerate(find_objects(ids), 1):
        mask = ids[box] == index
        raw = fraction[box][mask]
        area = min(float(raw.sum()), float(len(raw)))
        distances = ranks[box][mask]
        uniform = np.full(len(raw), area / len(raw))
        if area > 0 and area < len(raw) and np.ptp(distances) > 0:
            different += 1
        for name, new in [
            ("uniform", uniform),
            ("center", fill(-distances, area)),
            ("margin", fill(distances, area)),
        ]:
            result[name][box][mask] = new
            maximum = max(maximum, abs(float(new.sum()) - area) * cells)
    assert maximum < 1.0e-6
    checks = {}
    for name, value in result.items():
        assert np.array_equal(value[~formerly], fraction[~formerly])
        shifted = float(value.sum()) * cells
        discrepancy = abs(shifted - backed)
        assert discrepancy < 1.0e-6
        residual = abs(projection_depth * shifted - remaining_m3) if backed else None
        if residual is not None:
            assert residual < 1.0e-5
        outside = (fraction == 0.0) & (value > 0.0)
        checks[name] = dict(
            moved=int((np.abs(value - fraction) > 1.0e-12).sum()),
            newly_marked=int((outside & (value > 0.5)).sum()),
            unsupported=int(outside.sum()),
            unsupported_m2=cells * float(value[outside].sum()),
            area_error_m2=discrepancy,
            equivalent_error_m3=residual,
        )
    # This separate presence-only comparison intentionally has no volume guarantee.
    result["previous"] = np.where(observed, water, fraction)
    return result, dict(
        parts=n,
        ranked=different,
        observed=int(observed.sum()),
        prior_wet=int(formerly.sum()),
        equivalent_depth_m=projection_depth,
        projected_m2=backed,
        max_patch_error_m2=maximum,
        checks=checks,
    )


def controls():
    rng = np.random.default_rng(331)
    # Independent oracle assigns the target from rank counts, not sorting.
    for _ in range(120):
        values = rng.integers(0, 5, 28)
        area = float(rng.random() * values.size)
        expected = [
            np.clip(
                (area - int((values < v).sum())) / int((values == v).sum()), 0.0, 1.0
            )
            for v in values
        ]
        perm = rng.permutation(values.size)
        assert np.allclose(fill(values[perm], area), np.array(expected)[perm])
    x = np.array([[0.6, 0.3, 0.1, 0.0, 1.0, 0.5], [0.1, 0.2, 0.1, 0.2, 0.5, 0.0]])
    ok = np.ones(x.shape, bool)
    wet = ok.copy()
    wet[:, 3] = False
    a, info = recede(x, ok, wet, 60.0, 30.0)
    assert info["parts"] == 2
    assert np.allclose(a["center"][:, :3].sum(), x[:, :3].sum())
    b, _ = recede(x[::-1].T, ok[::-1].T, wet[::-1].T, 60.0, 30.0)
    for k in a:
        assert np.allclose(a[k], b[k].T[::-1])
    before = x.copy()
    same, _ = recede(x, ~ok, wet, 60.0, 30.0)
    assert all(np.array_equal(v, x) for v in same.values())
    assert np.array_equal(before, x)
    allwet, _ = recede(x, ok, ok, 60.0, 30.0)
    assert np.allclose(allwet["center"], allwet["uniform"])
    nothing, info = recede(x * 0.0, ok, ok, 0.0, 30.0)
    assert not nothing["center"].any() and info["equivalent_depth_m"] is None
    for bad in (-1.0, np.nan, np.inf, 1.5):
        try:
            recede(np.full_like(x, bad), ok, wet, 60.0, 30.0)
        except ValueError:
            pass
        else:
            raise AssertionError("Invalid area accepted")
    return dict(
        rank_oracle=120,
        orientation=True,
        separate=True,
        unknown=True,
        empty=True,
        identity=True,
    )
