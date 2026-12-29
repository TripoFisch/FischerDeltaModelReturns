"""Conservative unresolved shear challenge on unchanged historical water.

No new boundary source. Exchange transfers equal water in both directions,
and therefore only a difference of tracer masses between the two cells.
"""

import sys, json
from pathlib import Path
from contextlib import chdir
import numpy as np
from local_trials import start, rt
from port_source import baseline, HIST, HY, digest, PCT, CASES

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "throat"
OUT.mkdir(exist_ok=True)
ROUTES = ((443, 438, 439, 440, 441), (443, 438, 452, 440, 441))
MODES = ("local", "confined", "passing", "localnear")


def edges(g, w, i, tr, mode):
    single = mode == "localnear"
    net = tr.net
    idx = g.channel_ids.index
    j = idx(438)
    # Midpoint through velocity from the earlier 25 h only. The excursion
    # is the integrated positive half-wave of an equivalent sinusoidal tide.
    sl = slice(i - 300, i + 1)
    u = w.flow[sl, j, :].mean(1) * net.length[j] / w.volume[sl, j]
    excursion = np.sqrt(2.0) * np.std(u) * (12.4206 * 3600) / np.pi
    area = {ch: w.volume[sl, idx(ch)].mean() / net.length[idx(ch)] for ch in (439, 452)}
    pairs = {}
    for path in ROUTES:
        js = [idx(n) for n in path]
        assert all(net.down[l] == net.up[r] for l, r in zip(js[:-1], js[1:]))
        cells = np.concatenate([np.arange(net.first[k], net.last[k] + 1) for k in js])
        dx = net.dx[cells]
        _dist = np.cumsum(dx) - dx / 2
        frac = area[path[2]] / sum(area.values())
        # One crossing budget shared by the overlapping exchange pairs.
        # On a uniform grid m-cell jumps place m pairs across each face.
        m = 1 if single else max(1, int(round(0.25 * excursion / np.median(dx))))
        assert 0 < m < len(cells)
        for a, b in zip(cells[:-m], cells[m:]):
            if mode in ("local", "localnear") and not (
                net.channel_of[a] == j and net.channel_of[b] == j
            ):
                continue
            if mode == "confined" and net.channel_of[a] != net.channel_of[b]:
                continue
            pairs[a, b] = pairs.get((a, b), 0.0) + frac / m
    a, b = np.array(list(pairs)).T
    return a, b, np.array(list(pairs.values())), float(excursion)


def one(c, mode):
    with chdir(HIST / c):
        st, proof, obs, _ = start(c)
    w, src, g, i, last, tr, clock = st[:7]
    survey = json.loads((HY / (c + "-survey.json")).read_text())["positions"]["PCT"]
    pos = survey["cases"]["DWR 2026 PCT66"]["x"]
    assert obs[5][0] == PCT and g.channel_ids[obs[5][1]] == 438
    a, b, weight, length = edges(g, w, i, tr, mode)
    cells, rel = np.unique(np.r_[a, b], return_inverse=True)
    ia, ib = np.split(rel, 2)
    info = dict(
        mode=mode,
        case=c,
        links=len(a),
        excursion=length,
        minimum=1e30,
        closure=0.0,
        sweep=0.0,
        max_turnover=0.0,
        limited=0,
        visits=0,
    )
    original = tr._advance

    # The EC-density coefficient is a sensitivity scale only. At equal
    # layer depths internal wave speed is sqrt(g' H)/2. The extra exchange
    # is limited by the smaller section, half of it moving in each direction.
    def exchange(water):
        v = tr.v[cells]
        x = tr.c[cells]
        depth = 5
        speed = 0.5 * np.sqrt(9.81 * depth * (0.00075 / 1500.0) * np.abs(x[ia] - x[ib]))
        section = v / tr.net.dx[cells]
        if mode == "passing":
            velocity = (
                np.abs(water.q_end[tr.net.channel_of[cells]].mean(axis=1)) / section
            )
            speed = np.maximum(0.0, speed - np.maximum(velocity[ia], velocity[ib]))
        z = 0.5 * g.dt * speed * np.minimum(section[ia], section[ib]) * weight

        def collect(ls, rs):
            return np.bincount(ia, ls, len(v)) + np.bincount(ib, rs, len(v))

        total = collect(z, z) / v
        if total.max() > 0.5:
            f = 0.5 / np.maximum(0.5, total)
            z *= np.minimum(f[ia], f[ib])
            info["limited"] += 1
        info["max_turnover"] = max(
            info["max_turnover"], float((collect(z, z) / v).max())
        )
        flux = z * (x[ia] - x[ib])
        after = x + collect(-flux, flux) / v
        info["sweep"] += float(z.sum())
        info["visits"] += 1
        info["closure"] = max(
            info["closure"], float(abs((after - x) @ v) / max(1.0, x @ v))
        )
        assert after.min() >= 0 and after.max() <= x.max() + 1e-8
        tr.c[cells] = after

    def advance(water):

        steps = original(water)
        exchange(water)
        return steps

    def audit(k, q, *unused):
        for x in (q.c, q.cn, q.cp):
            assert np.isfinite(x).all()
            info["minimum"] = min(info["minimum"], float(x.min()))

    tr._advance = advance
    rr, y, _, budget = rt.qd.run(
        w,
        src,
        g,
        i,
        last,
        obs + [("km66", obs[5][1], pos)],
        every=3,
        start=tr,
        tally=audit,
    )
    reference = rt.validate(c, st, proof, rr, y, budget, info["minimum"])
    info["residual"] = float(reference["residual"])
    t = clock[rr]
    ts, v = baseline(c)
    np.testing.assert_array_equal(t, ts)
    assert info["visits"] == last - i
    assert info["closure"] < 1e-12 and info["max_turnover"] <= 0.5000001
    path = OUT / f"{c}-{mode}.npz"
    np.savez_compressed(path, t=t, y=y)
    info["sha256"] = digest(path)
    path.with_suffix(".json").write_text(json.dumps(info, indent=2) + "\n")
    print(c, mode, round(length), info["residual"], info["visits"], flush=True)


if __name__ == "__main__":
    for mode in sys.argv[2:] or MODES:
        assert mode in MODES and sys.argv[1] in CASES
        one(sys.argv[1], mode)
