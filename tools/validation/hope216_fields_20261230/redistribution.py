"""Conservative transfer of unresolved wetted area within one land unit."""

import numpy as np


def fill(scores, wanted):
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


def redistribute(labels, propensity, initial, thickness):
    # Inputs are equal-area cells. Keep one effective mean water depth per
    # occupied portion. Never infer hydraulic bottom from a display fraction.
    if (
        labels.shape != propensity.shape
        or labels.shape != initial.shape
        or labels.shape != thickness.shape
    ):
        raise ValueError("Aligned cell arrays required")
    if not np.isfinite(initial).all() or (initial < 0).any() or (initial > 1.0).any():
        raise ValueError("Invalid fraction")
    if not np.isfinite(thickness).all() or (thickness < 0).any():
        raise ValueError("Invalid thickness")
    changed = initial.copy().astype(float)
    delta = balance = 0.0
    for group in np.unique(labels[labels > 0]):
        where = labels == group
        if np.ptp(thickness[where]) > 1.0e-13:
            raise ValueError("No within-unit hydraulic gradient supported")
        n = where.sum()
        desired = min(n, initial[where].sum())
        values = fill(propensity[where], desired)
        changed[where] = values
        delta = max(delta, abs(float(values.sum() - desired)))
        balance = max(
            balance, abs(float(((values - initial[where]) * thickness[where]).sum()))
        )
    if delta > 1.0e-8 or balance > 1.0e-8:
        raise ArithmeticError("Storage changed")
    return changed, dict(area=delta, volume=balance)


def tests():
    labels = np.array([1, 1, 1, 0, 2, 2, 2, 2])
    score = np.array([1.0, 1.0, 4.0, 1.0, 1.0, 1.0, 1.0, 2.0])
    x = np.array([0.5, 0.5, 0.5, 0.3, 0.8, 0.8, 0.8, 0.8])
    thickness = np.where(labels == 1, 0.04, 0.06)
    y, _ = redistribute(labels, score, x, thickness)
    assert np.allclose(y, [0.75, 0.75, 0.0, 0.3, 1.0, 1.0, 1.0, 0.2])
    rng = np.random.default_rng(117)
    for _ in range(200):
        idx = rng.permutation(len(x))
        a = np.where(labels == 1, 7, labels)
        test, _ = redistribute(a[idx], score[idx], x[idx], thickness[idx])
        assert np.allclose(y[idx], test)
    try:
        fill(np.array([0.0]), 2.0)
    except ValueError:
        pass
    else:
        raise AssertionError("No rejection of impossible occupancy")
    return dict(
        legal_capacity=True, independent_permutations=200, excluded=True, ties=True
    )
