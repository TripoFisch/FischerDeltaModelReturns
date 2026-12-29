"""Field transfer with converging width. All dimensions in SI except reported ppt."""

import sys, cmath, ctypes as ct
from rigter import SCR, HERE, SHA, hashlib, PdfReader, np, pd, solve_banded, G

arr = np.ctypeslib.ndpointer(dtype=np.float64, flags=("C_CONTIGUOUS", "ALIGNED"))
step = ct.CDLL(str(SCR / "field.so")).exchange
step.argtypes = [ct.c_int] * 6 + [ct.c_double] * 6 + [arr] * 6
step.restype = ct.c_int


def tables():
    f = SCR / "tidalflume.pdf"
    assert hashlib.sha256(f.read_bytes()).hexdigest() == SHA
    book = PdfReader(f)
    data = {}

    def num(x):
        return np.nan if x == "-" else float(x.replace(",", "."))

    for line in book.pages[110].extract_text().splitlines():
        w = line.split()
        if len(w) == 15 and w[0][0].isalpha() and w[1].isdigit():
            data[w[0]] = dict(
                zip(
                    "A0 A1 a1 a2 B0 B1 Bf b1 b2 h0 h1 hf x1 C".split(),
                    map(num, w[1:]),
                    strict=True,
                )
            )
    rows = []
    for line in book.pages[111].extract_text().splitlines():
        w = line.split()
        if w and w[0] in data:
            assert len(w) == 10
            H, Q, S, P, L = map(num, w[2:7])
            rows.append(
                dict(
                    site=w[0],
                    date=w[1],
                    case=len(rows) + 1,
                    H=H,
                    Q=Q,
                    S=S,
                    P=P,
                    obs=L * 1000,
                    **data[w[0]],
                )
            )
    assert len(data) == 11 and len(rows) == 32
    return pd.DataFrame(rows)


def build(r, dx, extra=0):
    # Preserve the geometry transition and carry the asymptotic river section as a sensitivity.
    second = r.x1 > 0
    B = r.B1 if second else r.B0
    b = r.b2 if second else r.b1
    a = r.a2 if second else r.a1
    A = r.A1 if second else r.A0
    reach = r.x1 + b * np.log(B / r.Bf)
    limit = max(0.5 * r.P * np.sqrt(G * r.hf), 0.0)
    n = int(np.ceil((reach + extra * limit) / dx))
    x = (np.arange(n) + 0.5) * dx

    def section(y):
        y = np.minimum(y, reach)
        width = np.where(
            y < r.x1, r.B0 * np.exp(-y / r.b1), B * np.exp(-(y - r.x1) / b)
        )
        area = np.where(y < r.x1, r.A0 * np.exp(-y / r.a1), A * np.exp(-(y - r.x1) / a))
        return area, width

    area, width = section(x)
    inside = section(np.array([reach]))
    drift = abs(inside[0][0] / inside[1][0] / r.hf - 1)
    jump = max(
        abs(r.A0 * np.exp(-r.x1 / r.a1) / A - 1),
        abs(r.B0 * np.exp(-r.x1 / r.b1) / B - 1),
    )
    return area, width, reach, drift, jump


def harmonic(r, dx, extra=0):
    area, width, reach, drift, jump = build(r, dx, extra)
    n = len(area)
    depth = area / width
    note = dict(
        case=r.case,
        site=r.site,
        date=r.date,
        grid=dx,
        extension=extra,
        n=n,
        L=dx * n,
        H=r.H,
        Q=r.Q,
        S=r.S,
        P=r.P,
        C=r.C,
        reach=reach,
        drift=drift,
        jump=jump,
        expected=r.obs,
    )
    if drift > 0.1 or jump > 0.1:
        return note, "inconsistent geometry", None
    if r.h0 <= 0.5 * r.H:
        return note, "exposed mouth", None
    A = np.r_[r.A0, 0.5 * (area[:-1] + area[1:]), area[-1]]
    h = np.r_[r.h0, 0.5 * (depth[:-1] + depth[1:]), depth[-1]]
    om = 2j * np.pi / r.P
    length = np.full(n + 1, dx, dtype=float)
    length[0] = 0.5 * dx
    mod = -r.Q / A
    # Solve pressure differences and exact volume storage simultaneously.
    u = np.ones(n + 1)
    cosine = np.cos(2 * np.pi * (np.arange(64) + 0.5) / 64)
    for turn in range(100):
        velocity = mod[:, None] + np.maximum(u[:, None], 1.0e-7) * cosine
        fr = (
            2
            * (abs(velocity) * velocity * cosine).mean(1)
            / np.maximum(u, 1.0e-7)
            * G
            / (r.C**2 * h)
        )
        z = G * A / ((om + fr) * length)
        z[-1] = 0.0
        m = np.zeros((3, n), complex)
        m[0, 1:] = m[2, :-1] = -z[1:-1]
        m[1] = z[:-1] + z[1:] + om * dx * width
        v = np.zeros(n, complex)
        v[0] = z[0] * r.H * 0.5
        eta = solve_banded((1, 1), m, v)
        Q = z * (np.r_[r.H * 0.5, eta] - np.r_[eta, eta[-1]])
        np.testing.assert_allclose(Q[:-1] - Q[1:], om * dx * width * eta, atol=1.0e-6)
        diff = abs(abs(Q) / A - u).max()
        u = 0.5 * u + 0.5 * abs(Q) / A
        if diff < 1.0e-10:
            break
    assert diff < 1.0e-8
    bottom = depth - abs(eta)
    note.update(
        mouth=float(abs(Q[0]) / A[0]),
        trough=bottom.min(),
        oscillation=float((abs(eta) / depth).max()),
        linear_speed=u.max(),
        solved=turn,
    )
    if bottom.min() <= 0:
        return note, "dry cross-section", None
    samples = 360
    dt = r.P / samples
    phi = np.exp(om * dt * (np.arange(samples) + 0.5)) * np.sinc(1.0 / samples)
    discharge = (-r.Q + (Q[None, :] * phi[:, None]).real) / r.B0
    start = (area + width * eta.real) / r.B0
    norm = width / r.B0
    cycle = start + (discharge[:, :-1] - discharge[:, 1:]).sum(0) * dt / dx
    np.testing.assert_allclose(start, cycle, rtol=0, atol=1.0e-9)
    return note, "", (start, discharge, norm)


def test(r, grid, extra, arm, layers=8, cycles=160):
    note, reason, flow = harmonic(r, grid, extra)
    note.update(arm=arm, stable=False, fail=reason)
    if reason:
        return note
    start, q, widths = flow
    trace = np.zeros((cycles, 11))
    stat = np.zeros(8)
    n = len(start)
    profile = np.zeros((n, layers))
    cut = 0.01 / r.S
    periods = step(
        n,
        len(q),
        layers,
        cycles,
        arm,
        1,
        grid,
        r.P,
        r.C,
        r.S * 0.00075,
        cut,
        1.0,
        start,
        q,
        trace,
        stat,
        profile,
        widths,
    )
    if periods <= 0:
        note["fail"] = str(periods)
        return note
    a, b, bl, bh, tl, th, entered, left, counter, err, change = trace[periods - 1]
    assert stat[2] < 1e-5 and stat[3] < 1e-7 and stat[5] < 0.451
    note.update(
        cycles=periods,
        predicted=b,
        minimum=a,
        bed=bh,
        top=th,
        error=b - r.obs,
        edge=bool(stat[4] >= cut),
        residual=stat[2],
        qerr=stat[3],
        lowest=stat[0],
        highest=stat[1],
        cfl=stat[5],
        delta=abs(trace[periods - 1, :2] - trace[periods - 2, :2]).max(),
        stable=bool(err < 1e-6),
        drift_state=err,
        exchange=counter,
        gradient=stat[6],
    )
    return note


if __name__ == "__main__":
    settings = tables()
    if sys.argv[1] == "water":
        rows = []
        for dx in (500, 250):
            for extra in (0, 0.5):
                for r in settings.itertuples():
                    d, reason, _ = harmonic(r, dx, extra)
                    rows.append(dict(**d, fail=reason))
        a = pd.DataFrame(rows)
        a.to_csv(HERE / "world-water.csv", index=False)
        print(
            a[a.grid == 250]
            .groupby(["site", "fail"], dropna=False)[
                ["drift", "jump", "oscillation", "mouth", "trough", "L"]
            ]
            .agg(
                {
                    "drift": "max",
                    "jump": "max",
                    "oscillation": "max",
                    "mouth": "max",
                    "trough": "min",
                    "L": "min",
                }
            )
            .round(3)
            .to_string()
        )
    else:
        dx, extra, arm = int(sys.argv[1]), float(sys.argv[2]), int(sys.argv[3])
        rows = []
        first, last = map(int, sys.argv[4:6])
        for r in settings.itertuples():
            if first <= r.case <= last:
                d = test(r, dx, extra, arm)
                print(
                    r.case,
                    r.site,
                    d["fail"],
                    d.get("cycles", 0),
                    d.get("predicted", 0),
                    d["stable"],
                    flush=True,
                )
                rows.append(d)
        pd.DataFrame(rows).to_csv(
            HERE / f"world-{dx}-{extra:g}-{arm}-{first}.csv", index=False
        )
