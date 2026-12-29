"""The sharp two-endmember limit on a resolved, stable Lekhaven column.

Use the same archived baseline and comparison protocol as the other trials.
The sharp limit uses no fitted interface width or preceding layer state.
"""

import numpy as np

from rotterdam_flux import compare, zones


def sharp(levels, means, section, control):
    """A fresh upper cap and a saline lower tongue share the middle layer."""
    wet = (np.diff(levels, axis=1) < -0.001).all(axis=1)
    stable = (np.diff(means, axis=1) >= 0).all(axis=1) & (means[:, 2] > means[:, 0])
    active = wet & stable
    edges, gauges = zones(levels[active], section)
    upper, middle, lower = means[active].T
    fraction = (middle - upper) / (lower - upper)
    assert np.all((fraction >= 0.0) & (fraction <= 1.0))
    span = edges[:, 2] - edges[:, 1]
    nose = edges[:, 2] - fraction * span
    inventory = (nose - edges[:, 1]) * upper + (edges[:, 2] - nose) * lower
    residual = abs(inventory - middle * span) / np.maximum(1.0, middle * span)
    largest = float(residual.max(initial=0.0))
    assert largest < 1e-10
    # The original instrument convention assigns an exact interface tie to
    # the layer above it. A completely saline middle layer has no fresh cap.
    inside = (gauges > edges[:, 1:2]) & (gauges <= edges[:, 2:3])
    salty = (gauges > nose[:, None]) | (fraction[:, None] == 1.0)
    sample = np.where(salty, lower[:, None], upper[:, None])
    trial = control.copy()
    trial[active] = np.where(inside, sample, control[active])
    return trial, {
        "eligible_columns": int(active.sum()),
        "samples_in_middle_layer": inside.sum(axis=0).tolist(),
        "max_relative_inventory_error": largest,
    }


if __name__ == "__main__":
    compare("front", sharp)
