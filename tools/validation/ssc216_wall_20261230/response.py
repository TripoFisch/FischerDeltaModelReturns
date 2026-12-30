"""Apply a finite vertical resistance to the transient part of bed stress."""

import json
import sys
from pathlib import Path
from unittest.mock import patch

import numpy as np
import oscillatory as osc
import replay
from wall import VISC

KINDS = ("log", "eddy")
MODES = tuple(f"wall_{k}_{n}" for k in KINDS for n in ("lead", "one", "4", "8"))


def moments(B):
    b = B - 1 / 3
    return 1 / (45 * B * B), 1 / (175 * (3 * B) ** 2) + b / (25 * (3 * B) ** 3)


def expansion(B, n):
    b = B - 1 / 3
    if b < 0 or n < 0:
        raise ValueError("Invalid effective resistance")
    a = np.arange(1, n + 2) * np.pi
    r = a.copy()
    for _ in range(24):
        r = a + np.arctan(r / (1 + b * r * r))
    rates = r[:-1] ** 2
    weights = 2 / (1 + 3 * b + b * b * rates)
    a1, a2 = moments(B)
    ar = a1 - (weights / rates).sum()
    br = a2 - (weights / rates**2).sum()
    if min(ar, br) <= 0 or ar / br < r[-1] ** 2:
        raise ValueError("Inconsistent unresolved pole")
    return np.r_[rates, ar / br], np.r_[weights, ar * ar / br]


def transfer(B, n, x):
    s, w = expansion(B, n)
    return 1 / B + (w * x / (x + s)).sum()


def exact(B, x):
    q = np.sqrt(x)
    response = x * np.tanh(q) / (q - np.tanh(q))
    return response / (1 + (B - 1 / 3) * response)


class Response:
    def __init__(self, mode, u, stress):
        if mode not in MODES:
            raise ValueError(mode)
        _, k, method = mode.split("_")
        self.B = VISC[k]
        self.rate, self.weight = expansion(
            self.B, 0 if method in ("one", "lead") else int(method)
        )
        self.lead = method == "lead"
        self.previous = u.copy()
        self.state = np.zeros((len(self.rate), len(u)))
        self.k = self.speed(stress, u)

    def speed(self, stress, u):
        return np.divide(
            self.B * stress, 1000 * abs(u), out=np.zeros_like(stress), where=u != 0.0
        )

    def stress(self, u, instant, h, dt):
        dry = h <= 0.0
        du = u - self.previous
        self.previous = u.copy()
        self.previous[dry] = 0
        if self.lead:
            extra = moments(self.B)[0] * h * du / dt
        else:
            now = self.speed(instant, u)
            c = (self.k + now) / 2
            self.k = now
            self.k[dry] = 0.0
            a = self.rate[:, None] * np.divide(
                c * dt, h, out=np.zeros_like(h), where=h > 0
            )
            gain = -np.expm1(-a)
            self.state *= 1 - gain
            self.state += du * np.divide(gain, a, out=np.ones_like(gain), where=a > 0)
            self.state[:, dry] = 0.0
            extra = c * (self.weight @ self.state)
        value = abs(np.sign(u) * instant + 1000 * extra)
        value[dry] = 0
        if not np.isfinite(value).all():
            raise ValueError("Unphysical stress")
        return value


def run(water, model, date):
    ref = json.loads((Path(__file__).resolve().parent / "results.json").read_bytes())
    if not all(ref["eligible"][k] and ref["B"][k] == VISC[k] for k in KINDS):
        raise ValueError("Acoustic check did not support these wall laws")
    osc.Phase.records = {}
    with (
        patch.object(osc, "Column", Response),
        patch.multiple(replay, MODES=MODES, Intervention=osc.Phase),
    ):
        replay.replay(water, model, date, MODES)
    if set(osc.Phase.records) != set(MODES):
        raise ValueError("Unfinished runs")
    (model / f"{date}-wall.json").write_text(
        json.dumps(osc.Phase.records, allow_nan=False, indent=2) + "\n"
    )


if __name__ == "__main__":
    run(Path(sys.argv[1]), Path(sys.argv[2]), sys.argv[3])
