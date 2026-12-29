"""Hydraulic and observed tidal dock controls. All units in metres and seconds."""

from dock_read import (
    HERE,
    PDF,
    PdfReader,
    SCR as SCR,
    SHA,
    hashlib,
    np,
    pd,
    sample,
)

T = 1840.0
L = 10.0
B = 1.5


def trace(img, c):
    a = np.array(img.convert("RGB"))
    assert a.shape == (950, 1200, 3)
    # Axis intersections of all four independent charts.
    frame = a[67:802, 156:892]
    assert all((frame[:, q] == 0).all(1).sum() > 700 for q in (0, -1))
    assert all((frame[q] == 0).all(1).sum() > 700 for q in (0, -1))
    y, x = np.where((frame == np.array(c)).all(axis=-1))
    p = pd.Series(8.0 - y * (6.0 / 734.0), index=x * (T / 735.0)).groupby(level=0)
    t = p.median().index.to_numpy()
    s = p.median().to_numpy()
    return (
        t,
        s,
        dict(
            first=t.min(),
            last=t.max(),
            visible=len(t),
            gap=np.diff(t).max(),
            envelope=(p.max() - p.min()).max(),
        ),
    )


def inputs():
    p = PdfReader(PDF)
    assert hashlib.sha256(PDF.read_bytes()).hexdigest() == SHA
    data = {}
    for page, ix, l in [(39, 0, "m26"), (40, 0, "m27"), (48, 0, "j16"), (48, 1, "j18")]:
        img = p.pages[page - 1].images[ix].image
        for name, col in [
            ("river", (0, 0, 255)),
            ("back", (255, 0, 0)),
            ("target", (255, 0, 255)),
            ("surface", (0, 255, 0)),
        ]:
            t, s, note = trace(img, col)
            data[l, name] = (t, s)
            if not name == "surface":
                print(l, name, note)
    return data


def tide(t):
    theta = np.asarray(t)[..., None] * (2 * np.pi / T) * np.arange(1, 5)
    z = (
        np.dot(
            np.cos(theta - np.deg2rad([-134.9, 49.55, -62.63, 90.21])),
            np.array([1.754, 0.145, 0.158, 0.084]),
        )
        + 1.722
    )
    q = (
        np.dot(
            np.cos(theta - np.deg2rad([156.2, 16.65, -83.95, 46.9])),
            np.array([15.13, 3.099, 2.466, 1.02]),
        )
        - 0.2
    )
    return z / 100.0, q / 1000.0


def measure(q, t):
    return [float(np.trapezoid(v, t)) for v in (q, np.maximum(0, q), np.minimum(0, q))]


def sources(name, readings):
    return readings[
        {"target": "m26"}.get(name, name), "target" if name == "target" else "river"
    ]


def report():
    f = sample()
    a = inputs()
    t = np.arange(0, T + 1.0)
    h, q = tide(t)
    print("LW HW tidal prism L", h.argmin(), h.argmax(), np.ptp(h) * L * B * 1e3)
    d = []
    for k, (x, y) in f.items():
        for dt in (-2, 0, 2):
            for dy in (-0.01, 0, 0.01):
                area = np.interp(t - dt, x, y) + dy
                top, sin, sout = measure(area, t)
                bot, bin, bout = measure(1e3 * B * L * np.gradient(h) - area, t)
                d.append(
                    dict(
                        method=k,
                        seconds=dt,
                        offset=dy,
                        surface=top,
                        positive=sin,
                        negative=sout,
                        bottom=bot,
                        nearbed_in=bin,
                        nearbed_out=bout,
                    )
                )
    r = pd.DataFrame(d)
    print(r.query("seconds==0 and offset==0").round(1))
    r.to_csv(HERE / "dock-integrals.csv", index=False)
    rec = []
    for (case, code), (x, y) in a.items():
        step = np.diff(x)
        rec.append(
            dict(
                case=case,
                series=code,
                samples=len(x),
                dt=step.max(),
                first=x.min(),
                last=x.max(),
                minimum=y.min(),
                maximum=y.max(),
                average=np.interp(t, x, y).mean(),
                time_of_max=x[y.argmax()],
            )
        )
    pd.DataFrame(rec).to_csv(HERE / "dock-plots.csv", index=False)


if __name__ == "__main__":
    report()
