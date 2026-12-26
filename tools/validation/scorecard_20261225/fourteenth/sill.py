"""Sill geometry sensitivities, retaining the original bridge sensors."""

import sys
from unittest.mock import patch

import benicia
import numpy as np
import rebound
import reversal
import strait
from support import save

import survey
from period14 import OLD, source

REGIONS = {
    "west": [21, 22],
    "east": [24, 25],
    "both": [21, 22, 24, 25],
    "approach": [19, 20, 21, 22],
    "crest": [22],
    "exit": [24],
    "reach": [19, 20, 21, 22, 24, 25],
}


def section(heights, policy):
    # Resolve each two-kilometre volume by 20 equal subreaches. Zeroes
    # denote banks. Exclude them from top widths above mean water level.
    if policy == "throat":
        heights = heights[[np.argmin(np.maximum(-heights, 0.0).sum(1))]]
    if policy == "lip":
        heights = heights[[np.argmax(heights.min(1))]]
    if policy == "middle":
        heights = heights[9:11]
    z = np.r_[heights.min(), np.arange(np.ceil(heights.min() + 0.1), 1), 6.0]
    w = np.array([(heights < min(0.0, k)).sum(1) * 5.0 for k in z]).mean(1)
    perimeter = np.r_[0.0, np.cumsum(np.hypot(np.diff(w), 2 * np.diff(z)))]
    return [z.tolist(), w.tolist(), perimeter.tolist(), 2000.0]


def corrected(old, method):
    if method == "current":
        return old
    region, policy = method.split("-")
    assert policy in ("mean", "lip", "throat", "middle")
    h = survey.profiles()
    for i in REGIONS[region]:
        assert i != 23
        sec = section(h[i - 19], policy)
        old[i] = dict(old[i], section=sec, bed=sec[0][0], width=sec[1][-1])
    return old


def crests(method):
    region, smoothing = method.split("-")
    faces = {
        "survey": range(20, 26),
        "pier": [22, 23, 24],
        "outer": [20, 21, 22],
        "landward": [24],
        "channel": [21, 22, 24],
    }[region]
    span = int(smoothing)
    assert span in (1, 3, 5, 9)
    bottom = survey.profiles().reshape(-1, 480).min(1)
    result = {}
    for j in faces:
        start = (j - 20) * 20 + 10
        result[j] = float(
            np.convolve(
                bottom[start : start + 20], np.ones(span) / span, mode="valid"
            ).max()
        )
    return result


def run(p, method):
    # The initial state, remapping and turbulent exchange must use
    # the same stage/area curves as the momentum solve.
    hardware = benicia.inputs().fdmr_py
    solver = hardware.Layered
    modes = method.split("+")
    z = crests(modes[-1]) if method[-1].isdigit() else {}
    shape = "current" if z and len(modes) == 1 else modes[0]

    def build(cells, faces, *args, **kw):
        b = solver(cells, faces, *args, **kw)
        if z:
            assert all(tuple(faces[i][:2]) == (i - 1, i) for i in z)
            b.set_face_crests([z.get(i) for i in range(len(faces))])
        return b

    raw = strait.profiles

    def channels():
        return corrected(raw(), shape)

    with (
        patch.object(hardware, "Layered", build),
        patch.object(reversal, "source", source),
        patch.object(strait, "profiles", channels),
        patch.object(rebound, "profiles", channels),
    ):
        r = reversal.run(p, "current")
    if z:
        r["crests"] = {str(k): v for k, v in z.items()}
    r["trial"] = method
    return r


if __name__ == "__main__":
    method = sys.argv[1]
    for p in [s for s in sys.argv[2:] if s != "trace"] or OLD["bay"]:
        r = run(p, method)
        save(f"bay_{method}_{p}", r)
