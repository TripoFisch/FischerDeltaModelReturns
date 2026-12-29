"""Transport mechanisms from world trials on actual Delta reversals.

Only the hours preceding the launch can affect exchange parameters.
Subgrid pockets are distinct from the larger named hydraulic storage areas.
"""

from admittance import (
    G,
    HERE,
    SCR,
    area_at,
    history,
    json,
    loop,
    np,
    package,
    readnet,
    save,
    sys,
)
from coupled import HIST
from contextlib import chdir
from dataclasses import replace
from copy import deepcopy
import seed_cloud as sc
import pandas as pd

omega = 2 * np.pi / (3600 * 12.4206012)


def coefficients(c):
    w, _, g, i, *_ = history(c)[0]
    n = g.net
    folder = package(c) / ("20261119T1200Z-asof" if c == "nov19" else "run")
    survey, _ = readnet(folder / "output/hist_fc_mss.h5", 100, 4)
    V = w.volume[i - 299 : i + 1].astype(float)
    assert V.min() > 0
    A = V / n.length
    q = w.flow[i - 299 : i + 1].astype(float).mean(axis=2)
    U = q / A
    amp = np.ptp(V, axis=0) / 2.0
    r = amp / V.mean(axis=0)
    mean = np.mean(abs(U), axis=0)
    var = U.var(axis=0)
    basic = np.divide(var, 2 * omega * mean, out=np.zeros_like(r), where=mean > 0)
    active = (U.max(axis=0) > 0) & (U.min(axis=0) < 0) & (n.n > 1)
    d = pd.read_csv(HERE / "analogue-shape.csv")
    d = d[d.case == c].set_index("channel")
    _, zrough, _, _ = loop.factors(
        survey, np.arange(len(survey.channels)), V[:, : len(survey.channels)]
    )
    minimum = np.zeros_like(r)
    median = minimum.copy()
    shear = minimum.copy()
    narrow = minimum.copy().astype(bool)
    reliable = narrow.copy()
    for k, uid in enumerate(g.channel_ids):
        if not active[k] or uid not in d.index:
            continue
        row = d.loc[uid]
        ss = survey.channels[k][-1]
        lo = A[:, k].min()
        hi = A[:, k].max()
        widths = []
        for z in ss:
            curve = area_at(z, np.asarray(z[0]))
            if lo < curve.min() or hi > curve.max():
                continue
            wl, wh = np.interp([lo, hi], curve, z[1])
            widths.append(max(0.0, (wh - wl) / max(wh, 1.0e-10)))
        if len(widths) < 3 or len(widths) != len(ss) or row.frac < 0.1:
            continue
        minimum[k], median[k] = min(widths), np.median(widths)
        reliable[k] = True
        narrow[k] = (
            row.variation <= 0.10
            and row.br <= 2
            and row.links <= 2
            and not (row.open_ends or row.boundary)
        )
        rms = np.sqrt(np.mean(U[:, k] ** 2))
        ustar = rms * np.sqrt(G) * zrough[k] / row.depth ** (1.0 / 6.0)
        tau = row.width**2 / (np.pi**2 * 0.15 * row.depth * ustar)
        D = (
            0.011
            * rms**2
            * row.width**2
            / (row.depth * ustar)
            / (1 + (omega * tau) ** 2)
        )
        shear[k] = D / mean[k]
    frame = pd.DataFrame(
        dict(
            channel=g.channel_ids,
            volume=V.mean(0),
            low=V.min(0),
            ratio=r,
            active=active,
            speed=mean,
            var=var,
            configured=n.dispersion,
            basic=basic,
            predicted=r * basic,
            shear=shear,
            supported=reliable,
            narrow=narrow,
            limited=minimum,
            median=median,
        )
    )
    frame.to_csv(HERE / f"{c}-replacement.csv", index=False)
    print(
        active.sum(),
        reliable.sum(),
        narrow.sum(),
        np.percentile((r * basic)[active], [10, 50, 90]),
    )
    return frame


def choices(x):
    ref = x.configured.to_numpy()
    both = x.active.to_numpy()
    vel = x.basic.to_numpy()
    last = x.predicted.to_numpy()
    shelf = x.shear.to_numpy()
    stable = x.supported.to_numpy()
    slim = x.narrow.to_numpy()
    width = np.minimum(x.ratio, x["median"]).to_numpy()

    def rule(mask, a):
        return np.where(mask, a, ref)

    lengths = dict(
        unchangedd=ref,
        variance=rule(both, last),
        added=rule(both, np.hypot(last, ref)),
        floor=rule(both, np.maximum(last, ref)),
        allreach=last,
        quiet=rule(both, 0.0),
        shear=rule(stable, shelf),
        twoprocess=rule(stable, np.hypot(shelf, last)),
        shearfloor=rule(stable, np.maximum(shelf, ref)),
        simple=rule(slim, shelf),
        implicit=ref,
        ivar=rule(both, last),
        iten=rule(both, 0.1 * vel),
        ten=rule(both, 0.1 * vel),
        widthmix=rule(stable, width * vel),
    )
    pocket = np.where(
        both, np.minimum(x.low * 0.5, x.volume * x.ratio / (1 + x.ratio)), 0.0
    )
    volumes = dict(
        drypocket=0.0 * pocket,
        shortpocket=pocket,
        mainpocket=pocket,
        longpocket=pocket,
        simplepocket=slim * pocket,
        lowpocket=np.minimum(pocket, x.low * x.limited).to_numpy(),
        centralpocket=np.minimum(pocket, x.low * x["median"]).to_numpy(),
    )
    return lengths, volumes


def install(tr, dead, r):
    net = tr.net
    m = (dead / net.n)[net.channel_of]
    pocket = tr.c.copy()
    tr.v = tr.v - m
    assert tr.v.min() > 0
    original = tr.step
    inventory = tr.mass
    tr.mass = lambda: inventory() + float(pocket @ m)

    def exchange(duration):
        # Exchange has one relaxation time for the concentration difference.
        diff = tr.c - pocket
        factor = -np.expm1(-duration * omega / r)
        total = m + tr.v
        w = tr.c @ tr.v + pocket @ m
        tr.c[:] -= factor * diff * (m / total)
        pocket[:] += factor * diff * (tr.v / total)
        err = abs(tr.c @ tr.v + pocket @ m - w) / max(abs(w), 1.0)
        assert pocket.min() >= 0 and tr.c.min() >= 0 and err < 1.0e-12
        return err

    stats = dict(mass_error=0.0, volume_error=0.0, least=1.0e20, calls=0)

    def step(w):
        a = exchange(w.dt / 2)
        current = w.volume.astype(float) - dead
        assert current.min() > 0
        result = original(replace(w, volume=current))
        b = exchange(w.dt / 2)
        mismatch = np.max(
            abs(
                (tr.v + m) - (np.asarray(w.volume, dtype=float) / net.n)[net.channel_of]
            )
        )
        stats["mass_error"] = max(a, b, stats["mass_error"])
        stats["volume_error"] = max(mismatch, stats["volume_error"])
        stats["least"] = min(stats["least"], tr.v.min())
        stats["calls"] += 1
        assert mismatch < 1.0e-6
        return result

    tr.step = step
    return stats


def test(c, tags):
    rt = sc.rt
    rt.initialize = sc.research_start.initialize
    st, proof, stations, _ = rt.start(c)
    w, src, g, i, last, tr, clock = st[:7]
    pos = json.loads((HERE / (c + "-blind-map.json")).read_bytes())["points"]
    extra = [(k, g.channel_ids.index(ch), x) for k, ch, x in pos]
    base = tr.net.dispersion.copy()
    x = pd.read_csv(HERE / f"{c}-replacement.csv", float_precision="round_trip")
    lengths, volumes = choices(x)
    np.testing.assert_array_equal(base, lengths["unchangedd"])
    for tag in tags:
        v = deepcopy(tr)
        z = {}
        if tag in volumes:
            z = install(
                v, volumes[tag], dict(shortpocket=0.25, longpocket=4.0).get(tag, 1.0)
            )
            z.update(store=volumes[tag].sum(), cells=int((volumes[tag] > 0).sum()))
        else:
            v.net.dispersion[:] = lengths[tag]
            if tag in ("implicit", "ivar", "iten"):
                v.diffusion = "implicit"
            z.update(
                cells=int((v.net.dispersion != base).sum()), high=v.net.dispersion.max()
            )
        np.testing.assert_allclose(v.mass(), tr.mass(), rtol=1.0e-12)
        low = np.inf

        def audit(k, q, *_):
            nonlocal low
            for a in (q.c, q.cn, q.cp):
                assert np.isfinite(a).all()
                low = min(low, a.min())

        rr, y, _, b = rt.qd.run(
            w, src, g, i, last, stations + extra, every=3, start=v, tally=audit
        )
        z.update(rt.validate(c, st, proof, rr, y, b, low))
        with np.load(rt.HERE / (c + "-margin.npz")) as p:
            np.testing.assert_array_equal(clock[rr], p["t"])
            if tag in ("drypocket", "unchangedd"):
                np.testing.assert_array_equal(y[:, :43], p["y"])
            z["maximum"] = np.max(abs(y[:, :43] - p["y"]))
        save(c + "-" + tag + "-trial.json", z)
        np.savez_compressed(
            SCR / (c + "-" + tag + ".npz"), t=clock[rr], y=y[:, :43], western=y[:, 43:]
        )
        print(c, tag, z["maximum"], z["residual"], flush=True)


if __name__ == "__main__":
    c = sys.argv[1]
    if c == "prepare":
        for c in sys.argv[2:]:
            coefficients(c)
    else:
        with chdir(HIST / c):
            test(c, sys.argv[2:])
