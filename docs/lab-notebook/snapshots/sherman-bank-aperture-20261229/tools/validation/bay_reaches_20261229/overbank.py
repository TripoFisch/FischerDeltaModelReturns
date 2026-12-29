"""Keep total section width. Test elevated storage and equivalent parallel conveyance."""

import sys
from unittest.mock import patch
import numpy as np
from fdmr_plugins.dsm2 import shadow_transport as shadow
from fdmr_plugins.tidal_network import _section_at
from axial import (
    add,
    scaled,
    storage,
    check,
    sections,
    set_sections,
    KNOTS,
    area_at,
    transfer_mass,
)
from strip_trial import launch
from sherman import save

CHOICES = {
    "lowbench": (0.35, 0, None),
    "midbench": (0.35, 0.50, None),
    "upperreed": (0.35, 0.0, 0.08),
    "dual35": (0.35, None, 0.033),
    "dual80": (0.8, None, 0.033),
    "dualreed": (0.35, None, 0.08),
}


def change(sec, k):
    z, w, p = sec
    return list(z), (np.array(w) * k).tolist(), (np.array(p) * k).tolist()


def divide(s, share, lo, k):
    levels = sorted(
        set(s[0]).union([x for x in [lo, lo + 0.5] if s[0][0] < x < s[0][-1]])
    )
    zin = (levels, *_section_at(s, levels))
    f = share * np.clip((np.array(levels) - lo) * 2, 0.0, 1.0)
    return change(zin, 1 - f), change(zin, k * f)


def area(s, x):
    return np.maximum(area_at(s, np.array(x)), 0.0)


def conduct(area, p):
    return area * np.power(
        np.divide(area, p, out=np.zeros_like(area), where=np.array(p) > 0), 2 / 3
    )


def parallel(main, side, nside, proof):
    s = add(main, side)
    levels, w, p = s
    x = np.asarray(levels)
    a1 = area(main, x)
    a2 = area(side, x)
    k1 = conduct(a1, _section_at(main, x)[1])
    k2 = conduct(a2, _section_at(side, x)[1]) * (0.033 / nside)
    total = k1 + k2
    np.testing.assert_allclose(area(s, x), a1 + a2, atol=1e-6)
    pe = (a1 + a2) * np.power(
        np.divide(a1 + a2, total, out=np.zeros_like(total), where=total > 0), 1.5
    )
    assert np.isfinite(pe).all()
    merged = (levels, w, pe.tolist())
    xp = np.linspace(max(x[0], -1.0), 3.0, 801)

    def con(s):
        return conduct(area(s, xp), _section_at(s, xp)[1])

    goal = con(main) + con(side) * 0.033 / nside
    got = con(merged)
    z = dict(
        worst_dk=float(np.min(np.diff(got))),
        worst_old=float(np.min(np.diff(con(s)))),
        relative_error=float(abs(got - goal).max() / max(1, goal.max())),
        monotone=bool(np.all(np.diff(got) >= -1e-7)),
    )
    proof.append(z)
    return merged


def at(net, h, arm):
    f, lo, parallel_n = CHOICES[arm]
    x, y = (net.channel_ids.index(k) for k in [297, 281])
    lx, ly = net.channels[x][2], net.channels[y][2]
    a, b = sections(net, x), sections(net, y)
    assert net.channels[y][3] == net.channels[x][3] == 0.033
    if lo is None:
        old = [scaled(s, 1 - f) for s in a]
        moved = [scaled(s, f * lx / ly) for s in a]
    else:
        old, moved = zip(*(divide(s, f, lo, lx / ly) for s in a))
    proof = []
    combined = [
        add(d, m) if parallel_n is None else parallel(d, m, parallel_n, proof)
        for d, m in zip(b, moved, strict=True)
    ]
    delta = (
        storage(old, lx, KNOTS)
        + storage(combined, ly, KNOTS)
        - storage(a, lx, KNOTS)
        - storage(b, ly, KNOTS)
    )
    assert np.max(abs(delta)) < 1e-5
    z0, q = h.initial[1][x]
    z = np.mean(z0)
    share = float(
        storage(moved, ly, np.array([z]))[0] / storage(a, lx, np.array([z]))[0]
    )
    assert 0 <= share <= 1
    data = dict(
        share=share,
        at=float(z),
        bench=lo,
        added_n=parallel_n,
        off_by_m3=abs(delta).max(),
        parallel=proof,
    )
    set_sections(net, x, old)
    set_sections(net, y, combined)
    return data


class Survey(Exception):
    pass


def check_variants(net, h, arm):
    from copy import deepcopy

    d = {}
    for k in CHOICES:
        data = d[k] = at(deepcopy(net), h, k)
        print(
            k,
            round(data["share"], 3),
            [
                (round(v["worst_dk"], 3), round(v["relative_error"], 3), v["monotone"])
                for v in data["parallel"]
            ],
        )
    save("gradient-probe.json", d)
    raise Survey


def perform(c, arm):
    src = shadow.transfer
    meta = {}

    def apply(net, h, key):
        d = at(net, h, key)
        meta.update(d)
        assert all(row["monotone"] for row in d["parallel"])
        return d

    def transfer(base, warm, g, w, joins):
        t, proof = src(base, warm, g, w, joins)
        meta.update(transfer_mass(t, g, 297, 281, meta["share"]))
        return t, proof

    with patch.object(shadow, "transfer", transfer):
        launch(c, arm, apply)
    save(c + "-" + arm + "-inventory.json", meta)


if __name__ == "__main__":
    if sys.argv[-1] == "screen":
        import coupled

        try:
            coupled.run("oct03", "crosslook", check_variants)
        except Survey:
            pass
    else:
        perform(*sys.argv[1:])
