"""Compare historical replays on identical clocks."""

import sys
from unittest.mock import patch

import benicia
import numpy as np
import sill
import survey
from support import save

from period15 import OLD, source


def tables(mode):
    h = survey.profiles().reshape(-1, 480)
    policy, location = mode.split("-")
    indices = {
        "all": range(20, 26),
        "west": (20, 21, 22),
        "east": (23, 24, 25),
        "bridge": (23, 24),
    }
    # When testing the individual sills, retain the previous crest-only
    # constraint at every other inter-cell crossing.
    if location.startswith("face"):
        face = int(location[4:])
        assert 20 <= face <= 25
        indices[location] = [face]
    sections = {}
    for face in indices[location]:
        start = (face - 20) * 20 + 10
        span = h[start : start + 20]
        # Paired strips straddling the model face, an area throat,
        # or all samples in series between adjacent cell centres.
        if policy == "pair":
            span = span[9:11]
        elif policy == "throat":
            span = span[[np.argmax(span.sum(1))]]
        elif policy == "lip":
            span = span[[np.argmax(span.min(1))]]
        elif policy == "open":
            sections[face] = [[-100.0, 10.0], [1e6, 1e6]]
            continue
        else:
            assert policy in ("mean", "bottleneck", "series")
        # Count only the connected channel in each cross-section.
        bed = span.min(1).max() if policy in ("bottleneck", "series") else span.min()
        z = np.r_[bed, np.arange(np.floor(bed * 4 + 1), 1) * 0.25, 6.0]
        w = np.stack([(span < min(0.0, v)).sum(1) * 5.0 for v in z])
        width = w.mean(1)
        if policy == "bottleneck":
            width = w.min(1)
        if policy == "series":
            width = np.where(
                w.min(1) > 0, 1.0 / (1.0 / np.maximum(w, 1.0)).mean(1), 0.0
            )
        assert np.all(np.diff(width) >= 0) and width[-1] > 0
        sections[face] = [z.tolist(), width.tolist()]
    return sections


def run(p, method):
    hardware = benicia.inputs().fdmr_py
    native = hardware.Layered
    curves = {} if method == "current" else tables(method)

    def build(cells, faces, *args, **kw):
        b = native(cells, faces, *args, **kw)
        if "-face" in method:
            c = sill.crests("survey-1")
            b.set_face_crests([c.get(i) for i in range(len(faces))])
        for i, (z, w) in curves.items():
            assert tuple(faces[i][:2]) == (i - 1, i)
            b.set_face_opening(i, z, w)
        return b

    with patch.object(sill, "source", source), patch.object(hardware, "Layered", build):
        r = sill.run(p, "current")
    r["trial"] = method
    return r


if __name__ == "__main__":
    method = sys.argv[1]
    for p in [s for s in sys.argv[2:] if s != "trace"] or OLD["bay"]:
        r = run(p, method)
        save(f"bay_{method}_{p}", r)
