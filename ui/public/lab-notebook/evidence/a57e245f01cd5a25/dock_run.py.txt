"""Diagnostic side-basin dynamics, using no dock reading as a forcing."""

from dock_forcing import inputs, sources, sample, tide, HERE, SCR, np, pd, T, L, B
import ctypes as ct
import sys

arr = np.ctypeslib.ndpointer(dtype=np.float64, flags=("C_CONTIGUOUS", "ALIGNED"))
step = ct.CDLL(str(SCR / "dock.so")).exchange
step.argtypes = [ct.c_int] * 6 + [ct.c_double] * 6 + [arr] * 7 + [ct.c_double]
step.restype = ct.c_int


def series(supply, dt, height):
    mid = np.arange(0.5 * dt, T, dt)
    sea = np.interp(mid, *supply)
    h, _ = tide(np.arange(0, T + 0.01, dt))
    h = h + height
    assert np.ptp(h) < 0.041 and h.min() > 0.09
    return mid, sea, h


def column(seq, arm, dx=0.5, k=8, dt=2.0, C=50.0, height=0.11, count=35):
    mid, sea, h = series(seq, dt, height)
    s = len(mid)
    n = int(round(L / dx))
    dx = L / n
    q = (np.diff(h) / dt)[:, None] * np.linspace(L, 0, n + 1)
    profile = np.zeros((n, k))
    trace = np.zeros((count, 11))
    history = np.zeros((count, s, 7))
    stat = np.zeros(8)
    p = step(
        n,
        s,
        k,
        count,
        arm,
        1,
        dx,
        T,
        C,
        8 * 0.00075,
        0.01,
        0.0,
        np.full(n, h[0]),
        q,
        trace,
        stat,
        profile,
        sea / 8.0,
        history,
        sea.mean() / 8.0,
    )
    assert p > 0, p
    out = history[p - 1].copy()
    np.testing.assert_allclose(out[:, :2].sum(1), q[:, 0], rtol=1e-7, atol=1.0e-9)
    assert stat[2] < 1.0e-8 and stat[3] < 1.0e-8
    out[:, :2] *= 1000 * B
    out[:, 2:] *= 8.0
    return (
        mid,
        sea,
        out,
        dict(
            cycles=p,
            drift=trace[p - 1, -2],
            residual=stat[2],
            water_residual=stat[3],
            min_s=stat[0] * 8.0,
            max_s=stat[1] * 8.0,
            cfl=stat[5],
            dx=dx,
            k=k,
            C=C,
        ),
    )


def box(seq, mode, dt=2.0, height=0.11, count=35):
    mid, sea, h = series(seq, dt, height)
    v = h * B * L
    m = v[0] * sea.mean()
    z = np.empty((len(mid), 7))
    err = 0
    peak = 0.0
    low = 10.0
    for r in range(count):
        s0 = m / v[0]
        gain = 0
        for j, ss in enumerate(sea):
            old = m / v[j]
            wet = 0.5 * (h[j + 1] + h[j])
            tidal = (v[j + 1] - v[j]) / dt
            transfer = 0.0
            sides = 0.0
            if mode in ("entrainment", "both"):
                # Langendoen coefficient and the reference report's mean current.
                sides = 0.04 * 0.5 / np.sqrt(150.0) * B * wet
            if mode in ("head", "both"):
                transfer = (
                    0.25
                    * B
                    * wet
                    * np.sign(ss - old)
                    * np.sqrt(9.81 * wet * 0.00075 * abs(ss - old))
                )
            surface = tidal / 2 - transfer
            bed = tidal / 2 + transfer
            into = max(surface, 0) + max(bed, 0) + sides
            ds = dt * (ss * into + old * (tidal - into))
            gain += ds
            m += ds
            assert 0 <= m / v[j + 1] <= 8.0
            peak = max(peak, m / v[j + 1])
            low = min(low, m / v[j + 1])
            z[j, :2] = surface * 1000, bed * 1000
            z[j, 2:] = m / v[j + 1]
        err = max(err, abs(m - s0 * v[0] - gain))
    return (
        mid,
        sea,
        z,
        dict(
            cycles=count,
            drift=abs(m / v[0] - s0) / 8.0,
            residual=err / (B * 8),
            min_s=low,
            max_s=peak,
        ),
    )


def score(solver, data, surf, key, label, case, kwargs):
    dt = kwargs.get("dt", 2.0)
    mid, sea, a, note = solver(sources(key, data), case, **kwargs)
    tv = mid + 0.5 * dt
    actual = key if key != "target" else "m26"
    wall = actual.startswith("j")
    progress = np.interp(mid, *surf["yes" if wall else "no"])
    x, y = data[actual, "back"]
    back = np.interp(tv, x, y)

    def lag(i):
        return (tv[i.argmax()] - mid[sea.argmax()]) % T

    def amplitude(p):
        return np.ptp(p) / np.ptp(sea)

    q = a[:, 0]
    t = a[:, 2]
    return dict(
        case=key,
        kind=label,
        wall=wall,
        dt=dt,
        height=kwargs.get("height", 0.11),
        **note,
        positive=dt * np.maximum(0, q).sum(),
        negative=dt * np.minimum(0, q).sum(),
        lower_in=dt * np.maximum(a[:, 1], 0).sum(),
        lower_out=dt * np.minimum(a[:, 1], 0).sum(),
        rmse=np.sqrt(np.mean((q - progress) ** 2)),
        ref=np.sqrt(
            np.mean(
                (np.interp(mid, *surf["paperYes" if wall else "paperNo"]) - progress)
                ** 2
            )
        ),
        observed_lag=lag(back),
        lag=lag(t),
        observed_amplitude=amplitude(back),
        amplitude=amplitude(t),
        mean=t.mean(),
        observed_mean=back.mean(),
        salinity=np.sqrt(np.mean((t - back) ** 2)),
        back_surface=np.sqrt(np.mean((a[:, 6] - back) ** 2)),
        depth_contrast=(a[:, 4] - a[:, 3]).max(),
        early_over=dt * np.maximum(a[(mid > 1050) & (mid < 1250), 1], 0).sum(),
        into_seconds=dt * (a[:, 1] > 0).sum(),
    )


def run(sets):
    data = inputs()
    f = sample()
    for label, kw in sets:
        rows = []
        for c in ["target", "m26", "m27", "j16", "j18"]:
            for name, kind in (
                [(k, k) for k in ("tide", "entrainment", "head", "both")]
                if label == "main"
                else []
            ) + [("mixed", 0), ("shear", 4), ("stratified", 6)]:
                solver = box if type(kind) == str else column
                v = score(solver, data, f, c, name, kind, kw)
                print(
                    label,
                    c,
                    name,
                    round(v["lower_in"]),
                    round(v["salinity"], 3),
                    round(v["rmse"], 3),
                    v["drift"],
                    flush=True,
                )
                rows.append(v)
        pd.DataFrame(rows).to_csv(HERE / ("dock-" + label + ".csv"), index=False)


if __name__ == "__main__":
    settings = {
        "main": {},
        "deep": dict(height=0.118),
        "smooth": dict(C=65.0),
        "rough": dict(C=35.0),
        "small": dict(dx=0.25, dt=1.0),
        "sixteen": dict(k=16),
        "fast": dict(dt=1.0),
        "four": dict(k=4),
    }
    run([(s, settings[s]) for s in sys.argv[1:]])
