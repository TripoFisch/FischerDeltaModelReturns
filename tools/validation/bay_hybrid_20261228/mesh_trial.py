"""Use each available midpoint section once. Compare against unset control."""

import sys
from pathlib import Path
from unittest.mock import patch

import numpy as np
from breach import save
from path_trial import layout, BASE, run, experiment
from resistance_hypothesis import area_at

SUBSET = dict(meshup=(309,), meshdown=(310,))
LENGTH = dict(meshmass="lengthmass", meshdrag="lengthdrag", meshboth="lengthboth")


def half_steps(x):
    a = np.array(x, dtype=float)
    out = np.empty(2 * len(a) - 1)
    out[::2] = a
    out[1::2] = (a[1:] + a[:-1]) * 0.5
    return out.tolist()


def edit(net, h, name):
    receipt = experiment(net, h, LENGTH.get(name, "lengthref"))
    for number in SUBSET.get(name, (309, 310)):
        k = net.channel_ids.index(number)
        u, v, length, n, sections = net.channels[k]
        middle = net.midpoints[k]
        z, q = h.initial[1][k]
        assert len(z) == len(q) == len(sections) == len(middle) + 1
        resolved = [None] * (2 * len(middle) + 1)
        resolved[::2] = sections
        resolved[1::2] = middle
        levels = half_steps(z)
        area = np.array(
            [float(area_at(s, [w])[0]) for s, w in zip(resolved, levels, strict=True)]
        )
        assert area.min() > 0
        old = length * np.mean(0.25 * (area[:-2:2] + area[2::2]) + 0.5 * area[1::2])
        new = length * np.mean(0.5 * (area[1:] + area[:-1]))
        np.testing.assert_allclose(new, old, rtol=1e-12)
        net.channels[k] = u, v, length, n, resolved
        net.midpoints[k] = []
        h.initial[1][k] = levels, half_steps(q)
        receipt[str(number)].update(old=old, new=new, points=len(resolved))
    return receipt


def main(pkg, c, name):
    parent = layout.trial

    def check(case, w, src, grid, initial, *_):
        data = {}
        for ch in (309, 310):
            k = grid.channel_ids.index(ch)
            ref = np.load(Path("pair" + BASE) / "volume.npy", mmap_mode="r")[0, k]
            now = float(w.volume[0, k])
            data[str(ch)] = dict(index=k, predicted=now, reference=float(ref))
        save(case + "-" + name + "-grid.json", data)
        for row in data.values():
            np.testing.assert_allclose(row["predicted"], row["reference"], rtol=1e-6)

    def wrapped(*args, **kw):
        return parent(*args, **kw, history=check)

    with patch.object(layout, "trial", wrapped):
        run(pkg, c, name, edit=edit)


if __name__ == "__main__":
    main(Path(sys.argv[1]), sys.argv[2], sys.argv[3])
