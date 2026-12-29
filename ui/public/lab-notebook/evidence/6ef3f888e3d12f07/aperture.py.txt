"""Diagnostic side-basin dynamics, using no dock reading as a forcing."""

from dock_forcing import inputs, sources, sample, tide, HERE, SCR, np, pd, T, L, B
import ctypes as ct
import sys

arr = np.ctypeslib.ndpointer(dtype=np.float64, flags=("C_CONTIGUOUS", "ALIGNED"))
step = ct.CDLL(str(SCR / "control_dock.so")).exchange
step.argtypes = [ct.c_int] * 7 + [ct.c_double] * 6 + [arr] * 7 + [ct.c_double]
step.restype = ct.c_int


def series(supply, dt, height):
    mid = np.arange(0.5 * dt, T, dt)
    sea = np.interp(mid, *supply)
    h, _ = tide(np.arange(0, T + 0.01, dt))
    h = h + height
    assert np.ptp(h) < 0.041 and h.min() > 0.09
    return mid, sea, h


def column(
    seq,
    arm,
    dx=0.5,
    k=8,
    dt=2.0,
    C=50.0,
    height=0.11,
    count=35,
    scheme=0,
    contrast=0.00075,
):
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
        scheme,
        dx,
        T,
        C,
        8 * contrast,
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


def run(tags):
    data = inputs()
    surf = sample()
    selections = {
        "main": {},
        "fast": {"dt": 1.0},
        "small": {"dt": 1.0, "dx": 0.25},
        "depth": {"k": 16},
        "still": {"contrast": 0.0},
        "tenth": {"dt": 0.5, "dx": 0.125},
        "coarse": {"dx": 1.0},
        "long": {"count": 160},
    }
    for tag in tags:
        rows = []
        for i in [0, 1, 2, 4, 8, 12, 9, 13]:
            for key in ["m26", "m27", "j16", "j18"]:
                kw = dict(**selections[tag], scheme=i)
                record = score(column, data, surf, key, "control", 6, kw)
                record["scheme"] = i
                rows.append(record)
        p = pd.DataFrame(rows)
        if tag == "main":
            ref = pd.read_csv(HERE / "dock-main.csv").query(
                "kind=='stratified' and case!='target'"
            )
            np.testing.assert_allclose(
                p[p.scheme == 0].lower_in, ref.lower_in, rtol=1e-10
            )
        print(
            tag,
            p.groupby("scheme")[
                ["lower_in", "rmse", "salinity", "depth_contrast", "lag", "drift"]
            ]
            .mean()
            .round(5),
            flush=True,
        )
        p.to_csv(HERE / ("aperture-" + tag + ".csv"), index=False)


if __name__ == "__main__":
    run(sys.argv[1:])
