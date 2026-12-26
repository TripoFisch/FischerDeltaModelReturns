"""Apply the archived control and experimental plume alternatives."""

import sys
from unittest.mock import patch

import numpy as np
import returning
from support import save

from period16 import OLD, source


def weight(h, mode):
    # Pressure gradient relative to the previous semidiurnal cycle, or
    # the change in elevation at Hoek over the last hour. Positive is flood.
    sea, up = h[:2]
    head = sea - up
    j = np.arange(len(head))
    steps = round(12.42 * 6)
    start = np.maximum(0, j + 1 - steps)
    a = np.r_[0.0, np.cumsum(head)]
    avg = (a[j + 1] - a[start]) / (j + 1 - start)
    avg[:steps] = avg[steps - 1]
    slope = sea - sea[np.maximum(j - 6, 0)]
    if mode.startswith(("ebb", "flood", "power", "shear")):
        # A falling tide or seaward head can shut down the excess intrusion.
        q = (head - avg if mode.endswith("head") else slope) / 0.35
        if mode.startswith("ebb"):
            return np.clip(1 + q, 0.0, 1.0)
        if mode.startswith("flood"):
            return np.clip(q, 0.0, 1.0)
        if mode.startswith("power"):
            return np.clip(0.5 + 0.5 * q * np.abs(q), 0.0, 1.0)
        if mode.startswith("shear"):
            return np.clip(0.5 + 0.5 * np.sign(q) * np.sqrt(np.abs(q)), 0.0, 1.0)
    if mode in ("smooth", "drain", "adverse", "accelerate", "contrast", "slack"):
        # Normalize by the restoring head or rate over spin-up. A smooth
        # response avoids oscillating between two limiting values at slack.
        rate = slope / np.maximum(0.05, np.sqrt(np.mean(slope[:288] ** 2)))
        dh = (head - avg) / np.maximum(0.05, np.sqrt(np.mean((head - avg)[:288] ** 2)))
        velocity = {
            "smooth": rate,
            "drain": dh,
            "adverse": np.minimum(rate, dh),
            "accelerate": np.maximum(rate, dh),
            "contrast": rate + dh,
            "slack": 0.5 * (rate + dh),
        }[mode]
        return 0.5 + 0.5 * np.tanh(velocity)
    if mode.startswith("rate"):
        steps = round(6 * float(mode[4:]))
        phase = (sea - sea[np.maximum(j - steps, 0)]) * 6 / steps / 0.35
        return np.clip(0.5 + 0.5 * phase, 0.0, 1.0)
    phase = {
        "head": (head - avg) / 0.35,
        "rise": slope / 0.35,
        "tide": (sea - np.mean(sea[:288])) / 0.65,
        "level": head / 0.35,
        "front": (head - avg + slope) / 0.55,
    }[mode]
    return np.clip(0.5 + 0.5 * phase, 0.0, 1.0)


def adjusted(h, mode, raw):
    kind, cut = mode.split("-")
    mean, length = raw(h, "spinmix200-2200")
    acc = weight(h, kind)
    scale = float(cut) / 100.0
    return mean, length - scale * (1 - acc) * np.maximum(0.0, length - 440.0)


def run(p, method):
    with patch.object(returning, "source", source):
        if method in ("current", "spinmix200-2200"):
            return returning.run(p, method)
        ramps = returning.ramps
        with patch.object(returning, "ramps", lambda h, m: adjusted(h, method, ramps)):
            result = returning.run(p, "spinmix200-2200")
        return dict(result, trial=method)


if __name__ == "__main__":
    method = sys.argv[1]
    for p in [v for v in sys.argv[2:] if v != "trace"] or OLD["nl"]:
        save(f"nl_{method}_{p}", run(p, method))
