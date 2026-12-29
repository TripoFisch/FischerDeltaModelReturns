"""Nonlinear station-only forecasting on sealed, earlier discharge histories."""

from clock_inputs import (
    DAY,
    DETAILED,
    HERE,
    PERIODS as PERIODS,
    SCR,
    assemble,
    basis,
    center,
    digest,
    fit,
    fit_ok,
    folder,
    json,
    np,
    pd as pd,
    read,
    save,
    sys,
    vector,
)
from collections import defaultdict

M2, S2, N2, K1, O1 = DETAILED[:5]
extra = [
    S2 / 2,
    1 / (1 / M2 + 1 / N2),
    1 / (2 / M2 + 1 / S2),
    1 / (1 / K1 + 1 / M2),
    1 / (1 / O1 + 1 / M2),
    M2 / 4,
]
rnd = [1 / (1 / x + 0.5 / 336.0) for x in extra]
reserve = SCR / "modal"
reserve.mkdir(exist_ok=True)


def columns(h, b, scale):
    A = basis(h, DETAILED)
    z = A @ b / scale
    n = len(DETAILED)
    w = A @ np.r_[-b[n:], b[:n]] / scale
    d = A[:, [3, 4, 5, n + 3, n + 4, n + 5]] @ b[[3, 4, 5, n + 3, n + 4, n + 5]] / scale
    s = A[:, [0, 1, 2, n, n + 1, n + 2]] @ b[[0, 1, 2, n, n + 1, n + 2]] / scale

    def nonlinear(a, q, d, s):
        return np.c_[a**2, a * abs(a), a**3, a * q, a * a * q, d * s, a * (q * q)]

    return {
        "added": basis(h, extra),
        "false": basis(h, rnd),
        "tensor": nonlinear(z, w, d, s),
        "amp": (z * np.hypot(z, w))[:, None],
        "mirror": nonlinear(w, z, d, s),
    }


def correction(a, b, x, y, p):
    # Remove constant and known harmonics by fitting to the earlier sample only.
    span = x @ np.linalg.lstsq(x, a, rcond=None)[0]
    q = a - span
    f = b - p @ np.linalg.lstsq(x, a, rcond=None)[0]

    def calc(ridge):
        beta = np.linalg.solve(q.T @ q + ridge * len(q) * np.eye(q.shape[1]), q.T @ y)
        return f @ beta, f, beta

    return calc


def local(v, h):
    hp = vector(v)
    e = v - center(v)
    j = np.isfinite(e)
    X = basis(hp[j], DETAILED)
    P = basis(h, DETAILED)
    base = np.c_[np.ones(len(X)), X]
    target = np.c_[np.ones(len(P)), P]
    b = np.linalg.lstsq(X, e[j], rcond=None)[0]
    scale = max(1.0e-6, np.std(X @ b))
    y = (e[j] - X @ b) / scale
    old = columns(hp[j], b, scale)
    new = columns(h, b, scale)
    z = {}
    for k, a in old.items():
        fun = correction(a, new[k], base, y, target)
        r, path, beta = fun(0.01)
        z[k] = r * scale
        if k == "added":
            z["hard"] = fun(0.10)[0] * scale
        if k == "tensor":
            raw = path * scale
            coef = beta
    return z, raw, coef


def guard():
    x = vector(np.zeros(28 * DAY))
    t = np.arange(1, 1345) / 4
    r = columns(x, np.arange(1, 19) / 4.0, 10.0)
    a = np.c_[np.ones(len(x)), basis(x, DETAILED)]
    b = np.c_[np.ones(len(t)), basis(t, DETAILED)]
    record = {}
    for k, v in r.items():
        f = correction(v, np.zeros((len(t), v.shape[1])), a, a[:, 1] + 2 * a[:, 6], b)
        e = np.max(abs(f(0.01)[0]))
        assert e < 1.0e-8
        record[k] = e
    z, _, _ = local(x * 0 + 515, t)
    record["still"] = max(abs(b).max() for b in z.values())
    assert record["still"] < 1.0e-8
    save("river-mode-algebra.json", record)


def initiate(v, t):
    vt = v[-7 * DAY :]
    vp = v[: -7 * DAY]
    r, path, beta = local(v, t)
    vals = {"soft": 0.0, "hard": 0.0, "fixed": 0.25}
    if fit_ok(vp):
        h = np.arange(1, len(vt) + 1) / 4.0
        q, _, _ = local(vp, h)
        y = vt - center(vt) - basis(h, DETAILED) @ fit(vp, vector(vp), DETAILED)
        ok = np.isfinite(y)
        if ok.sum() >= 5 * DAY:
            a = q["tensor"][ok]
            den = a @ a
            val = a @ y[ok] / den if den > 1.0e-9 else 0.0
            vals.update(soft=np.clip(val, 0.0, 1.0), hard=float(val > 0.5))
    return r, path, beta, vals


def lock_modal(y):
    by_issue = defaultdict(dict)
    file = json.loads((HERE / f"flow-earlier-{y}.json").read_text())
    meta = json.loads((HERE / f"flow-starts-{y}.json").read_text())
    for tag, row in meta.items():
        if "skip" in row:
            continue
        m, site, delay = tag.split("-")
        w, _ = read([file[m + "-" + site]])
        end = row["issue"] - int(delay) * 3600
        assert end == row["latest"]
        past = end + np.arange(1 - 28 * DAY, 1) * 900
        assert past.max() == end
        v = np.array([w.get(int(k), [np.nan])[0] for k in past])
        h = np.arange(1, 1345) / 4 + int(delay)
        with np.load(folder / f"{y}-{tag}.npz") as src:
            ref = src["quarter"]
        assert digest(ref) == row["checks"]["quarter"]
        np.testing.assert_array_equal(
            ref, assemble(np.r_[np.full(32 * DAY, np.nan), v], h)["quarter"]
        )
        cell = (ref, initiate(v, h) if fit_ok(v) else None)
        by_issue[(m, delay)][tag] = cell
    report = {}
    keys = "added false tensor amp mirror hard reverse rankone ranktwo softgate hardgate fixedgate".split()
    for issue, group in by_issue.items():
        for tag, (ref, q) in group.items():
            f = {k: np.zeros_like(ref) for k in keys}
            other = [
                val[2]
                for name, (r, val) in group.items()
                if name != tag and val is not None
            ]
            gate = None
            if q:
                r, path, beta, gate = q
                f.update(r)
                f["reverse"] = -r["tensor"]
                for opt, w in gate.items():
                    f[opt + "gate"] = r["tensor"] * w
                if len(other) >= 4:
                    modes = np.linalg.svd(np.stack(other), full_matrices=False)[2]
                    for k, n in enumerate(["rankone", "ranktwo"], 1):
                        span = modes[:k]
                        f[n] = path @ (span.T @ (span @ beta))
            z = {"reference": ref}
            for k, a in f.items():
                z[k] = ref + a * 0.25
                z[k + "full"] = ref + a
            assert all(np.isfinite(a).all() for a in z.values())
            np.savez_compressed(reserve / f"{y}-{tag}.npz", **z)
            report[tag] = dict(
                active=bool(q),
                others=len(other),
                weight=gate,
                checks={k: digest(a) for k, a in z.items()},
            )
    save(f"river-mode-{y}.json", report)


if __name__ == "__main__":
    guard()
    if len(sys.argv) > 1:
        lock_modal(int(sys.argv[1]))
