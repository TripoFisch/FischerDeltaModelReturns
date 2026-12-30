"""Apply a directional crossing-time reconstruction to issued fields alone."""

import numpy as np


def shift(w, lag):
    western = w.cells[:, 2]
    eastern = w.cells[:, :2].mean(axis=1)
    first = w.hours - lag
    second = w.hours + lag
    active = (np.minimum(first, second) >= w.hours[0]) & (
        np.maximum(first, second) <= w.hours[-1]
    )
    # Preserve the same 1:2 cell count as in the instantaneous regional control.
    moved = (
        np.interp(first, w.hours, western) + 2 * np.interp(second, w.hours, eastern)
    ) / 3
    return w.join(
        np.where(active, w.east * moved + (1 - w.east) * w.regional, w.regional)
    )


def predict(w):
    lag = 3 / np.maximum(w.east, 0.5)
    np.testing.assert_allclose(
        shift(w, np.zeros_like(lag)), w.forecast["regional"][:, 0], rtol=0, atol=1e-10
    )
    return {
        "wind": shift(w, lag),
        "constant": shift(w, 3.0),
        "opposite": shift(w, -lag),
    }


if __name__ == "__main__":
    from weather_lock import run

    run("changefront", predict)
