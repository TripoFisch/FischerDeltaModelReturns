"""Compare fixed versus moving wet area without changing any network flow."""

from replacement import (
    HERE,
    HIST,
    SCR,
    chdir,
    choices,
    history,
    install,
    np,
    omega,
    pd,
    replace,
    sys,
    test,
)
import replacement

choices0 = choices
install0 = install


def prepare():
    rows = []
    invalid = []
    for c in "aug19 sep03 oct03 oct18 nov02 nov19".split():
        x = pd.read_csv(HERE / f"{c}-replacement.csv", float_precision="round_trip")
        w, src, g, i, last, _, clock = history(c)[0][:7]
        V = w.volume[i : last + 1].astype(float)
        for name, d in choices0(x)[1].items():
            for k in np.flatnonzero(V.min(0) <= d):
                invalid.append(
                    dict(
                        case=c,
                        arm=name,
                        channel=g.channel_ids[k],
                        store=d[k],
                        lowest=V[:, k].min(),
                        first=int(clock[i + np.flatnonzero(V[:, k] <= d[k])[0]]),
                        count=int((V[:, k] <= d[k]).sum()),
                    )
                )
    pd.DataFrame(invalid).to_csv(HERE / "exposed-water.csv", index=False)
    for c in "aug19 sep03 oct03 oct18 nov19".split():
        from region_review import assembly

        names = "mainpocket shortpocket longpocket simplepocket lowpocket centralpocket".split()
        h, y, held, sites, z = assembly(c, names)
        for k, t in z.items():
            for j, n in enumerate(sites):
                ok = np.isfinite(y[:, j])
                if ok.sum() < 24:
                    continue

                def rms(a):
                    return np.sqrt(np.mean(((a - y)[ok, j]) ** 2))

                rows.append(
                    dict(
                        case=c,
                        arm=k,
                        site=n,
                        n=ok.sum(),
                        before=rms(z["prior"]),
                        after=rms(t),
                    )
                )
    pd.DataFrame(rows).to_csv(HERE / "feasible-pockets.csv", index=False)


def dynamic(tr, dead, r, x, mode):
    net = tr.net
    fixed = net.channel_of

    def cells(a):
        return (a / net.n)[fixed]

    pre = x.volume.values
    toe = x.low.values
    if mode == "uppertoe":
        toe = (toe + pre) / 2
    if mode in ("moving", "lowwet", "middlewet", "nobank"):

        def volume(v):
            return v * (dead / pre)
    else:
        # Fill linearly over the prelaunch low-to-mean range, all
        # target storage is submerged at the mean or higher.
        ratio = np.divide(dead, pre - toe, out=np.zeros_like(dead), where=pre > toe)

        def volume(v):
            return np.minimum(
                np.minimum(dead, ratio * np.maximum(v - toe, 0.0)), 0.5 * v
            )

    m = cells(volume(tr.v[net.first] * net.n))
    tr.v = tr.v - m
    p = tr.c.copy()
    assert tr.v.min() > 0 and m.min() >= 0
    advance = tr.step
    old = tr.mass
    tr.mass = lambda: old() + float(p @ m)
    stats = dict(
        error=0.0, water=0.0, calls=0, submerged=0.0, drained=0.0, minimum=1.0e20
    )

    def verify(before):
        assert min(tr.v.min(), p.min(), tr.c.min(), m.min()) >= 0
        after = tr.c @ tr.v + p @ m
        err = abs(after - before) / max(1.0, before)
        assert err < 1.0e-11
        stats["error"] = max(stats["error"], err)

    def exchange(dt):
        before = tr.c @ tr.v + p @ m
        change = -np.expm1(-dt * omega / r) * (tr.c - p) / (m + tr.v)
        tr.c[:] -= change * m
        p[:] += change * tr.v
        verify(before)

    def step(w):
        target = volume(w.volume.astype(float))
        dst = cells(target)
        exchange(0.5 * w.dt)
        # Drain before falling water can expose the old storage.
        before = tr.c @ tr.v + p @ m
        a = np.maximum(m - dst, 0.0)
        tr.c[:] += (p - tr.c) * (a / (tr.v + a))
        tr.v += a
        m[:] = np.minimum(m, dst)
        verify(before)
        fixedlow = m[net.first] * net.n
        current = w.volume.astype(float) - fixedlow
        assert current.min() > 0
        n = advance(replace(w, volume=current))
        before = tr.c @ tr.v + p @ m
        b = dst - m
        assert b.min() >= -1.0e-8 and np.min(tr.v - b) > 0
        p[:] += (tr.c - p) * np.divide(b, dst, out=np.zeros_like(b), where=dst > 0)
        tr.v -= b
        m[:] = dst
        verify(before)
        exchange(0.5 * w.dt)
        stats["calls"] += 1
        stats["water"] = max(
            stats["water"], np.max(abs((tr.v + m) - cells(w.volume.astype(float))))
        )
        stats["submerged"] += b.sum()
        stats["drained"] += a.sum()
        stats["minimum"] = min(stats["minimum"], tr.v.min())
        assert stats["water"] < 1.0e-6
        return n

    tr.step = step
    return stats


def move(c, tags):
    x = pd.read_csv(HERE / f"{c}-replacement.csv", float_precision="round_trip")
    base, d = choices0(x)
    moving = dict(
        moving=d["mainpocket"],
        toe=d["mainpocket"],
        uppertoe=d["mainpocket"],
        lowwet=d["lowpocket"],
        middlewet=d["centralpocket"],
        nobank=d["drypocket"],
        shelfwet=d["centralpocket"],
        slopewet=d["lowpocket"],
    )
    replacement.choices = lambda frame: (base, moving)
    for key in tags:
        replacement.install = lambda tr, dead, r: dynamic(tr, dead, r, x, key)
        test(c, [key])
        if key == "nobank":
            with (
                np.load(SCR / f"{c}-nobank.npz") as a,
                np.load(SCR / f"{c}-drypocket.npz") as b,
            ):
                for k in ["y", "western", "t"]:
                    np.testing.assert_array_equal(a[k], b[k])


if __name__ == "__main__":
    c = sys.argv[1]
    if c == "prepare":
        prepare()
    else:
        with chdir(HIST / c):
            move(c, sys.argv[2:])
