"""Propagate low-frequency offsets separately from oscillatory tide."""

import numpy as np
from engine import TRAIN, N

from clocks import entire, matrices
from stage import generation, measures, predicted


def data(y, A):
    a = entire(A, y)
    d = y - a[:N]
    last = np.isfinite(d[-100:])
    n = int(last.sum())
    shift = 0.0
    level = np.nanmean(y)
    if n >= 50:
        shift = np.nanmean(d[-100:])
        level = np.nanmean(y[-100:])
    use = np.isfinite(d)
    days = TRAIN / 24.0
    trend = np.column_stack([np.ones(N), days - 14])
    intercept, slope = np.linalg.lstsq(trend[use], d[use], rcond=None)[0]
    agree = (
        np.sign(shift) * min(abs(shift), abs(intercept))
        if intercept * shift > 0
        else 0.0
    )
    return a, shift, level, agree, slope, n


def forecasts(y, A):
    a, m, lo, g, b, n = data(y, A)
    days = TRAIN / 24.0
    level = a[:N].mean()
    center = a[N:]
    # Interpolate in the bounded coordinate using only valid prelaunch samples.
    z = np.clip(y, 1.001, 59999.999)
    log = np.log((z - 1.0) / (60000.0 - z))
    zg, sm, _, zshift, _, _ = data(log, A)

    def inv(x):
        return 1 + 59999.0 / (1 + np.exp(-np.clip(x, -35.0, 35.0)))

    gain = max(1.0, level + g) / max(1.0, level)
    out = {
        "flat": center + m,
        "fade": center + m * np.exp(-days / 3.0),
        "agreed": center + g,
        "mean25": np.full(N, lo),
        "daily": lo + (center - level),
        "proportional": center * gain,
        "logtide": inv(zg[N:]),
        "logshift": inv(zg[N:] + sm),
        "logagree": inv(zg[N:] + zshift),
        "slope": center + g + 7.0 * b * (1 - np.exp(-days / 7.0)),
    }
    info = {
        "shift": m,
        "approved": g,
        "prior": level,
        "n": n,
        "ratio": gain,
        "limited": {tag: int(((q < 1) | (q > 60000)).sum()) for tag, q in out.items()},
    }
    return {tag: np.clip(x, 1.0, 60000.0) for tag, x in out.items()}, info


def build(w, k):
    base = predicted("clocks", k)
    A = matrices(w)[0]
    info = {}
    fields = {}
    for f, y in measures(w).items():
        if f not in ("upper", "lower"):
            continue
        pred, info[f] = forecasts(y, A)
        np.testing.assert_allclose(
            entire(A, y)[N:], base[f]["local_stress"], atol=1.0e-8, rtol=1.0e-10
        )
        fields[f] = pred
    if "upper" in fields:
        fields["delta"] = {
            tag: fields["lower"][tag] - v for tag, v in fields["upper"].items()
        }
        fields["mid"] = {
            tag: (fields["lower"][tag] + v) * 0.5 for tag, v in fields["upper"].items()
        }
    return fields, info


if __name__ == "__main__":
    generation("reservoir", build)
