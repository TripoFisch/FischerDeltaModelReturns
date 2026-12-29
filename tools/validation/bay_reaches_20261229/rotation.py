"""Forecast local discharge from a sealed 72-hour gauge history.

The optional predictions here modify a measurement estimate only. None can
supply flux to the salt or water solver. End-time water inputs are matched
to the earlier study, including the half-step interpolation convention.
"""

import json

import numpy as np

from current import CASES, SCR, TR, data, digest, history, mean, mt, pivot, save
from mouth_seal import primary
from stress_flow import coeff, predict

OMEGA = 2 * np.pi / 12.4206012
CYCLES = [12.4206012, 23.93447, 6.2103006]
ROOT = SCR / "timing"
ROOT.mkdir(exist_ok=True)


def shift_parameters(b):
    if b is None:
        return 1.0, 0.0
    return float(np.hypot(*b)), float(np.arctan2(b[1], b[0]) / OMEGA)


def fit_sparse(x, y, k):
    # Calculate the solver derivative before selecting valid timestamps.
    v = np.isfinite(x + y)
    if v.sum() < 144 or min(sum(a) for a in np.split(v, 4)) < 12:
        return None
    if k == "rolling":

        def anomaly(z):
            kernel = np.ones(100)
            support = np.convolve(v, kernel, "valid")
            a = np.full(len(v), np.nan)
            q = np.convolve(np.where(v, z, 0.0), kernel, "valid") / np.maximum(
                1.0, support
            )
            a[50:-49] = z[50:-49] - np.where(support >= 67, q, np.nan)
            return a

        a = anomaly(x)
        delta = np.gradient(a) * 4 / OMEGA
        z = anomaly(y)
        keep = v & np.isfinite(a + z + delta)
        if sum(keep) < 24:
            return None
        A = np.c_[a, delta][keep]
        rhs = z[keep]
    else:
        matrix = np.c_[x, np.gradient(x) * 4 / OMEGA, y][v]
        U = np.c_[np.ones(len(x)), np.linspace(-1.0, 1.0, len(x))][
            v, : 1 if k == "level" else 2
        ]
        g = matrix - U @ np.linalg.lstsq(U, matrix, rcond=None)[0]
        A = g[:, :2]
        rhs = g[:, 2]
    if np.linalg.cond(A) > 1.0e6:
        return None
    b = np.linalg.lstsq(A, rhs, rcond=None)[0]
    return b if b[0] > 0 else None


def separate(z, t, n):
    ok = np.isfinite(z)
    H = mt.basis(t, CYCLES[:n])
    D = np.c_[np.ones(len(t)), np.linspace(-1.0, 1.0, len(t)), H]
    b = np.linalg.lstsq(D[ok], z[ok], rcond=None)[0][2:]
    # Re((cos + i sin)*(u - i v)) = u cos + v sin.
    return H[:, :n] + 1j * H[:, n:], b[:n] - 1j * b[n:]


def bands(x, y, water, wave, b, n):
    if np.isfinite(y).sum() < 144:
        return water.copy(), water.copy()
    u = np.arange(1 - len(x), 1) / 4
    t = np.arange(1, len(wave) + 1) / 12
    ok = np.isfinite(y)
    _, a = separate(np.where(ok, x, np.nan), u, n)
    _, d = separate(y, u, n)
    design, c = separate(wave, t, n)
    floor = max(1.0e-12, 0.01 * float(np.sum(abs(a) ** 2)))
    response = (np.conj(a) * d + floor) / (abs(a) ** 2 + floor)
    delta = np.real(design @ ((response - 1) * c))
    rest = wave - np.real(design @ c)
    base = water + pivot(delta)
    if b is None:
        return base, base.copy()
    return base, base + pivot((b[0] - 1) * rest + b[1] * np.gradient(rest) * 12 / OMEGA)


def options(x, y, water, demand):
    b = coeff(x, y)
    h, theta = shift_parameters(b)
    baseline = predict(water, b)
    wave = water - mean(water)
    ix = np.arange(len(wave))

    def turn(scale, dt):
        change = scale * np.interp(ix + 12 * dt, ix, wave) - wave
        return water + pivot(change)

    s = theta * theta / (theta * theta + 0.25**2)
    z = dict(
        solver=water.copy(),
        existing=baseline,
        literal=turn(h, theta),
        lag=turn(1.0, theta),
        gain=turn(h, 0.0),
        reverse=turn(h, -theta),
        deadband=turn(h, np.sign(theta) * max(0.0, abs(theta) - 0.25)),
        reliability=turn(h, theta * s),
        halfturn=turn(h, 0.5 * theta),
    )
    for k in ["linear", "level", "rolling"]:
        z[k] = predict(water, fit_sparse(x, y, k))
    for n in (2, 3):
        z[f"modes{n}"], z[f"remain{n}"] = bands(x, y, water, wave, b, n)
    increment = np.zeros_like(wave)
    residual = increment
    if demand is not None:
        increment = (demand - mean(demand)) - (baseline - mean(baseline))
        t = np.arange(1, len(water) + 1) / 12
        H = mt.basis(t, mt.DETAILED[:6])
        residual = increment - H @ np.linalg.lstsq(H, increment, rcond=None)[0]
    z.update(
        blend=baseline + 0.25 * pivot(increment),
        trace=baseline + 0.0625 * pivot(increment),
        residual=baseline + 0.25 * pivot(residual),
    )
    volume = max(
        abs((a - water).sum()) / max(1.0, abs(water).sum()) for a in z.values()
    )
    assert volume < 1e-10 and all(np.isfinite(a).all() for a in z.values())
    return z, dict(
        phase_minutes=60 * theta,
        gain=h,
        valid=b is not None,
        volume=float(volume),
        demand=demand is not None,
        observed=int(np.isfinite(y).sum()),
    )


def scenarios():
    # Positive training offsets require moving the last admissible timestamp earlier.
    return [
        ("base", 0, 0, 0, 1.0, False),
        ("delay24", 24, 0, 0, 1.0, False),
        ("gaps", 0, 0, 0, 1.0, True),
        ("trainingearly", 0, -1, 0, 1.0, False),
        ("traininglate", 0, 1, 0, 1.0, False),
        ("bothearly", 0, -1, -1, 1.0, False),
        ("bothlate", 0, 1, 1, 1.0, False),
        ("toohigh", 0, 0, 0, 1.03, False),
        ("toolow", 0, 0, 0, 0.97, False),
        ("bothhigh", 0, 0, 0, 1.03, False),
        ("bothlow", 0, 0, 0, 0.97, False),
        ("early", 0, 0, -1, 1.0, False),
        ("late", 0, 0, 1, 1.0, False),
        ("withinprior", 0, 0, 0, 1.0, False),
    ]


def forecast(row, mid, flow, clock, series, issue, end):
    name, delay, train, verify, scale, missing = row
    prior = name == "withinprior"
    stop = issue - 4 * 86400 if prior else issue - delay * 3600 - 900 * max(train, 0)
    first = issue - 72 * 3600 if prior else issue
    last = issue if prior else end
    if prior and any(
        start < last and start + length * 3600 >= first + 300
        for _, start, length in mt.starts(2026)
    ):
        return
    k = int(np.searchsorted(clock, stop))
    assert clock[k] == stop
    t = stop + np.arange(1 - 60 * 96, 1) * 900
    obs = t + train * 900
    assert obs[-1] <= first - delay * 3600
    v = np.array([series.get(int(u), [np.nan])[0] for u in obs]) * scale
    if missing:
        v[(np.arange(len(v)) // 12) % 4 == 3] = np.nan
    x = np.interp(t[-288:], mid[:k], flow[:k])
    mask = (clock[1:] > first) & (clock[1:] <= last)
    target = clock[1:][mask][2::3]
    ht = (mid[mask] - stop) / 3600.0
    assert ht.min() > 0
    try:
        point = primary(v, ht)[0]["tensor"]
    except ValueError as exc:
        if str(exc) not in ("history", "inadequate complete windows"):
            raise
        point = None
    fields, info = options(x, v[-288:], flow[mask], point)
    info.update(
        first=int(first),
        stop=int(obs[-1]),
        last=int(last),
        offset=int(verify * 900),
        factor=scale if name.startswith("both") else 1.0,
    )
    return target, {m: np.interp(target, mid[mask], a) for m, a in fields.items()}, info


def create():
    db = data()
    regs = json.loads((TR / "public-flow.json").read_text())
    records = {}
    for case in CASES:
        st, _ = history(case)
        w, _, g, i, _, _, clock = st[:7]
        mid = clock[1:] - 150
        for ch in mt.CHANNEL:
            j = g.channel_ids.index(ch)
            a = regs[str(ch)]["fraction"]
            flow = w.flow[1:, j].astype(float) @ np.array([1 - a, a])
            for row in scenarios():
                item = forecast(row, mid, flow, clock, db[ch], clock[i], clock[-1])
                if item is None:
                    continue
                t, z, info = item
                if row[0] == "base":
                    with np.load(SCR / f"{case}-current{ch}.npz") as earlier:
                        for m, tag in [
                            ("solver", "solver"),
                            ("existing", "shortphase"),
                        ]:
                            np.testing.assert_allclose(
                                z[m],
                                np.interp(t, earlier["t"], earlier[tag]),
                                rtol=1.0e-10,
                                atol=1.0e-7,
                            )
                name = f"{case}-{ch}-{row[0]}"
                np.savez_compressed(ROOT / f"{name}.npz", time=t, **z)
                records[name] = dict(**info, hash={k: digest(a) for k, a in z.items()})
        print(case, len(records), flush=True)
        del st, w
    save("rotation-lock.json", records)


if __name__ == "__main__":
    create()
