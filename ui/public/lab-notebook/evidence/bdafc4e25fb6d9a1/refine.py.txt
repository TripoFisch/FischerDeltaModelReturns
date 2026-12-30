"""Time-step error diagnostic. Force a constant target within each 300 s water step."""

import sys
from pathlib import Path
from unittest.mock import patch

import memory
import numpy as np

REFINE = {"mid1": 1, "mid4": 4, "mid8": 8}


def midpoint(mode, old, target, depth, dt):
    n = REFINE[mode]
    h = dt / n
    active = depth > 0
    coefficient = np.divide(-0.4 * h, depth, out=np.zeros_like(depth), where=active)
    b = np.sqrt(target)

    def fraction(x, scale):
        a = np.sqrt(x)
        speed = np.divide(
            x + a * b + target, a + b, out=np.zeros_like(a), where=a + b > 0
        )
        return -np.expm1(scale * coefficient * speed)

    for _ in range(n):
        f = fraction(old, 0.5)
        mid = (1 - f) * old + f * target
        f = fraction(mid, 1)
        old = (1 - f) * old + f * target
    return np.where(active, old, 0.0)


def slack():
    h = np.array([4.0])
    u = np.array([0.02])
    exact = (u / (1 + 0.2 * u * 300 / h)) ** 2
    result = {}
    for mode in ("cascade", *REFINE):
        step = memory.advance if mode == "cascade" else midpoint
        y = step(mode, u**2, np.zeros_like(u), h, 300)
        result[mode] = float((y / exact - 1)[0])
    return result


if __name__ == "__main__":
    print(slack(), flush=True)
    with patch.multiple(memory, advance=midpoint, MODES=tuple(REFINE)):
        memory.run(Path(sys.argv[1]), Path(sys.argv[2]), sys.argv[3])
