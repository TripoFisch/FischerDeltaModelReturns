"""Separate two fully computed forecast curves without looking up future measurements."""

import numpy as np
from pairshadow import run

MODES = ("regional_fast", "difference_fast", "two_days")


def slow(prediction, width):
    if len(prediction) < width:
        raise ValueError("Forecast is shorter than the required averaging width")
    x = np.arange(len(prediction))
    mean = np.convolve(prediction, np.ones(width) / width, mode="valid")
    return np.interp(x, np.arange(len(mean)) + (width - 1) / 2, mean)


def scenarios(regional, difference):
    result = {}
    hours = np.arange(len(regional)) * 0.25
    pair = 0.5 * (regional + difference)
    for k, component, width in zip(
        MODES, (regional, difference, regional), (100, 100, 196), strict=True
    ):
        gap = component - pair
        change = gap - slow(gap, width)
        output = pair + change - change[0] * np.exp(-hours / 24)
        assert abs(output[0] - pair[0]) < 1e-9
        result[k] = output
    return result


if __name__ == "__main__":
    run("routeshape", MODES, scenarios)
