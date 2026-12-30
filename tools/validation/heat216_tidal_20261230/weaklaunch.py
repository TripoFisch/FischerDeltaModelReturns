"""Partition matched error at each location into baseline, daily and intraday."""

import numpy as np
from sections import retained, review


def layers(times, error):
    weights = np.bincount(times)
    sums = np.bincount(times, weights=error)
    daily = np.divide(sums, weights, out=np.zeros_like(sums), where=weights > 0)
    within = error - daily[times]
    bias = error.mean()
    parts = np.array(
        [bias * bias, np.mean((daily[times] - bias) ** 2), np.mean(within**2)]
    )
    assert abs(parts.sum() - np.mean(error**2)) < 1e-10
    return [float(bias), float(parts[1]), float(parts[2])]


def coverage(frame, name, index, y, x):
    phases = retained(frame, name, index, y, x)
    phases["error"] = [layers(index // 96, z - y) for z in x]
    return phases


def unchanged(*_):
    return {}, {}


if __name__ == "__main__":
    review("weaklaunch", (), unchanged, coverage)
