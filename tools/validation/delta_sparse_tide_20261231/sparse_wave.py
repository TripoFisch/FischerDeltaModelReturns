"""Forecast-only response at four samples per day. Never interpolate truth."""

from dataclasses import dataclass

import numpy as np
from tidal_shape import RESPONSE, W, limit

MODES = ("week", "fortnight", "smooth")
STEP = 21600
N = 56
INDEX = np.arange(N)
PHASE = np.exp(6j * W * INDEX)


def demean(x):
    """Center each daily block, including each column of a design matrix."""
    z = x.reshape(len(x) // 4, 4, -1)
    return (z - z.mean(axis=1, keepdims=True)).reshape(x.shape)


def projector(begin, days):
    """Separate the lunar tide from daily and alternating nuisance signals."""
    design = demean(
        np.column_stack(
            (
                PHASE.real,
                PHASE.imag,
                (-1.0) ** INDEX,
                np.cos(np.pi * INDEX / 2),
                np.sin(np.pi * INDEX / 2),
            )
        )
    )
    subset = design[4 * begin : 4 * (begin + days)]
    if np.linalg.matrix_rank(subset) != 5:
        raise ValueError("singular harmonic fit")
    inverse = np.linalg.pinv(subset)
    return inverse[0] - 1j * inverse[1]


# Each fitted block is a subset of predictions from just one issue.
SLICES = [slice(4 * j, 4 * (j + 7)) for j in range(8)]
WEEKS = [projector(j, 7) for j in range(8)]
WHOLE = {d: projector(0, d) for d in (13, 14)}


def harmonic(x, week):
    y = demean(x)
    days = len(y) // 4
    ph = PHASE[: len(y)]
    if not week:
        return ph * (WHOLE[days] @ y)
    coeff = np.array([a @ y[sl] for a, sl in zip(WEEKS, SLICES) if sl.stop <= len(y)])
    starts = np.clip(INDEX[: len(y)] // 4 - 3, 0, days - 7)
    return ph * coeff[starts]


def curvature(x):
    """Real harmonic amplitude at an interior point, without phase rotation."""
    center = np.empty_like(x)
    center[1:-1] = (x[:-2] + x[2:]) / 2
    center[0], center[-1] = x[1], x[-2]
    return (x - center) / (1 - np.cos(W * 6))


def restrict(x, diff):
    return np.concatenate(
        [
            limit(x[i : i + 4], diff[i : i + 4], (0.0, np.inf)) - x[i : i + 4]
            for i in range(0, len(x), 4)
        ]
    )


def response(values, weight):
    x = np.asarray(values, dtype=float)
    if (
        x.shape not in ((N,), (N - 4,))
        or not np.isfinite(x).all()
        or min(x) < 0
        or not 0 <= weight <= 1
    ):
        raise ValueError("invalid forecast or rank")
    delta = (1 - weight) * RESPONSE["delay"] + weight * RESPONSE["storage"] - 1
    return {
        "week": restrict(x, (delta * harmonic(x, True)).real),
        "fortnight": restrict(x, (delta * harmonic(x, False)).real),
        "smooth": restrict(x, delta.real * curvature(x)),
    }


@dataclass(frozen=True)
class Fit:
    status: str
    changes: dict
    recovery: dict


def fit(rows, issue, pub, rank, dense, *, partial=False):
    """The sparse estimates are fixed before comparing with hourly estimates."""
    points = sorted(
        (t, x)
        for t, x in rows
        if (t - issue) % STEP == 0 and issue < t and pub < t <= pub + N * STEP
    )
    times = [t for t, _ in points]
    first = issue + ((pub - issue) // STEP + 1) * STEP
    if (
        len(times) < (N - 4 if partial else N)
        or len(times) > N
        or times != list(range(first, first + len(times) * STEP, STEP))
    ):
        return Fit("forecast clock", {}, {})
    if len(times) < N:
        # Supplemental test. Only complete blocks participate in the fit.
        points = points[: N - 4]
        times = times[: N - 4]
    if rank is None:
        return Fit("map unavailable", {}, {})
    changes = response([x for _, x in points], rank)
    estimate = {
        t: tuple(float(changes[k][i]) for k in MODES) for i, t in enumerate(times)
    }
    reference = {}
    for d in (1, 2):
        start = 4 * (d - 1)
        group = times[start : start + 4]
        if not all(t in dense for t in group):
            continue
        truth = np.array([dense[t] for t in group], dtype=float)
        truth -= truth.mean()
        for k in MODES:
            err = changes[k][start : start + 4] - truth
            reference[d, k] = float(truth @ truth), float(err @ err)
    return Fit("eligible", estimate, reference)
