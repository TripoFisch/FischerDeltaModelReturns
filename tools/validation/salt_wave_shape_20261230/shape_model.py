"""Station-only conductivity candidates using observations through launch."""
import numpy as np
from scipy.stats import rankdata

OPTIONS = ("shape", "relax", "split")


def background(x):
    # The earlier station study used 97 quarter hours with at least 78 present.
    valid = np.isfinite(x)
    n = np.r_[0, np.cumsum(valid)]
    sums = np.r_[0., np.cumsum(np.where(valid, x, 0.))]
    left = np.clip(np.arange(len(x)) - 48, 0, len(x) - 97)
    count = n[left + 97] - n[left]
    return np.where(count >= 78, (sums[left + 97] - sums[left]) / np.maximum(1, count), np.nan)


def transfer(wave, reference):
    # Equal ranks receive equal values. Restore the forecast's spread and mean.
    if wave.std() <= 1.e-8 or reference.std() <= 1.e-8:
        return wave
    mapped = np.quantile(reference, (rankdata(wave) - .5) / len(wave))
    if mapped.std() <= 1.e-8:
        return wave
    return wave.mean() + wave.std() * (mapped - mapped.mean()) / mapped.std()


def forecasts(history, anchor, lag, echo):
    assert np.isfinite(anchor + lag + echo).all()
    np.testing.assert_allclose(anchor, .5 * (lag + echo), rtol=1.e-10)
    day = background(anchor)
    shape = anchor.copy()
    recent = history[-1344:]
    wave = recent - background(recent)
    present = np.isfinite(wave)
    if present.sum() >= .8 * 1344:
        mapped = transfer(anchor - day, wave[present])
        shape = .5 * (day + mapped + anchor)
    last = background(history)[-1]
    bias = last - day[0] if np.isfinite(last) else 0.
    relax = anchor + bias * np.exp(-np.arange(1, len(day) + 1) / 100.)
    split = background(lag) + echo - background(echo)
    return {k: np.maximum(0., v) for k, v in zip(OPTIONS, (shape, relax, split))}
