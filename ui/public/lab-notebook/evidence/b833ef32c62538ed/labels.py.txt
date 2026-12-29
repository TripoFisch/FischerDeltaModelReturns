"""Directional end-member tracing on a closed ten-reach water inventory.

Tag on last entry only. Water that exits and comes back has a new label.
Hydraulic faces have already been reconciled within file precision.
"""

import sys, os
import numpy as np
from sherman import INTERNAL, PORTS, SCR, save


def trace(c, resolution):
    with np.load(SCR / (c + "-faces.npz")) as data:
        nodes, x, idx, vol, dt, n = [
            data[k] for k in ("nodes", "x", "idx", "v", "dt", "n")
        ]
    n = n * resolution if resolution else np.ones_like(n)
    p = len(n)
    j = np.repeat(np.arange(p), n)
    right = np.cumsum(n) - 1
    left = right - n + 1
    count = len(j)
    ends = np.r_[left, right]
    f = np.flatnonzero(j[1:] == j[:-1])
    k = j[f]
    u = (f + 1 - left[k]) / n[k]
    # Face index order in x is all upstream ends followed by all downstream.
    face_id = np.array(
        [
            list(PORTS).index(v) if v in PORTS else len(PORTS) + INTERNAL.index(v)
            for v in nodes
        ]
    )
    internal = ~np.isin(nodes, list(PORTS))
    fixed = np.eye(len(PORTS) + 1)
    mix = np.zeros((len(PORTS) + len(INTERNAL), len(fixed)))
    mix[: len(PORTS)] = fixed[1:]
    assert np.array_equal(face_id[idx], np.arange(len(PORTS)))
    supplied = np.r_[vol[0].sum(), np.zeros(len(PORTS))]
    out = np.zeros((len(PORTS), len(fixed)))
    mass = vol[0, j, None] / n[j, None] * fixed[0]
    lo = 1.0
    hi = 0.0
    err = 0.0
    adv = 0
    for t, row in enumerate(x):
        start = vol[t, j] / n[j]
        end = vol[t + 1, j] / n[j]
        # Linear face interpolation = equal volume change per subcell.
        q = (1 - u) * row[k] - u * row[k + p]
        away = np.maximum(-row, 0.0)
        toward = np.maximum(row, 0.0)
        donor = np.where(q >= 0, f, f + 1)
        loss = np.bincount(donor, abs(q), count) + np.bincount(ends, away, count)
        steps = max(1, int(np.ceil(1.5 * np.max(loss / np.minimum(start, end)))))
        qi = np.bincount(face_id, away, len(mix))
        supplied[1:] += toward[idx]
        for step in range(steps):
            ff = step / steps
            volume = start * (1 - ff) + end * ff
            tag = mass / volume[:, None]
            lo = min(lo, tag.min())
            hi = max(hi, tag.max())
            err = max(err, abs(tag.sum(1) - 1).max())
            # Mix all incoming water at the five internal nodes.
            feed = tag[ends] * away[:, None]
            mix[len(PORTS) :] = 0
            np.add.at(mix, face_id[internal], feed[internal])
            mix[len(PORTS) :] /= np.maximum(1e-14, qi[len(PORTS) :, None])
            out += feed[idx] / steps
            delta = np.zeros_like(mass)
            inside = tag[donor] * q[:, None]
            delta[f] -= inside
            delta[f + 1] += inside
            np.add.at(delta, ends, toward[:, None] * mix[face_id] - feed)
            mass += delta / steps
            adv += 1
    final = mass / (vol[-1, j, None] / n[j, None])
    lo = min(lo, final.min())
    hi = max(hi, final.max())
    err = max(err, abs(final.sum(1) - 1).max())
    closure = np.max(abs(mass.sum(0) + out.sum(0) - supplied) / np.maximum(1, supplied))
    assert max(err, hi - 1, -lo) < 1e-8 and closure < 1e-6, (lo, hi, err, closure)
    scale = dt * len(x)
    return dict(
        cells=count,
        steps=adv,
        minimum=lo,
        maximum=hi,
        unity_error=err,
        budget_relative=closure,
        input_m3=supplied.tolist(),
        remaining_m3=mass.sum(0).tolist(),
        exits_m3=out.tolist(),
        sac_to_donlon_m3_s=out[2:4, 1:3].sum() / scale,
        donlon_to_sac_m3_s=out[:2, 3:5].sum() / scale,
        sac_return_fraction=out[:2, 1:3].sum() / supplied[1:3].sum(),
        south_return_fraction=out[2:4, 3:5].sum() / supplied[3:5].sum(),
        unresolved_fraction=out[:, 0].sum() / out.sum(),
    )


if __name__ == "__main__":
    c = sys.argv[1]
    data = {"source": ["initial", *PORTS.values()], "sinks": list(PORTS.values())}
    for r in [0, 1, 2]:
        d = data[str(r)] = trace(c, r)
        print(
            c,
            r,
            *(
                round(d[k], 4)
                for k in (
                    "sac_to_donlon_m3_s",
                    "donlon_to_sac_m3_s",
                    "sac_return_fraction",
                    "south_return_fraction",
                )
            ),
            d["budget_relative"],
            flush=True,
        )
    save(c + "-labels.json", data)
