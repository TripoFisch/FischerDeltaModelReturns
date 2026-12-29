"""Check the tide calculation against a nonlinear channel, without salt data."""

from rigter import dataset, wave, HERE, SCR, np, pd, OM, P, B
from ctypes import CDLL, c_int, c_double
import sys

step = CDLL(str(SCR / "rigter.so")).cycle
arr = np.ctypeslib.ndpointer(dtype=np.float64, flags=("C_CONTIGUOUS", "ALIGNED"))
step.argtypes = [c_int] * 3 + [c_double] * 6 + [arr] * 3
step.restype = c_int


def calculate(r, spacing, samples):
    n = round(r.L / spacing)
    dx = r.L / n
    sub = int(np.ceil(42 * P / (samples * dx)))
    h, q, _, _ = wave(r, n)
    a = np.column_stack((r.H + h.real, 0.5 * (q[1:] + q[:-1]).real - r.Q / B))
    water = np.empty((samples, n))
    flux = np.empty((samples, n + 1))
    for i in range(120):
        previous = a.copy()
        if step(n, samples, sub, dx, P, r.Q / B, r.H, r.W, r.C, a, water, flux):
            raise ValueError(r.case)
        drift = abs(a - previous).max(axis=0)
        if max(drift) < 5e-7:
            break
    mis = max(
        abs(
            np.diff(np.vstack((water, a[:, 0])), axis=0)
            + np.diff(flux, axis=1) * P / (samples * dx)
        ).max(),
        0.0,
    )
    assert mis < 1.0e-9 and np.min(water) > 0.0
    # Exact periodic velocity field for repeated tracer cycles. The mismatch
    # in volume at the last instant is spread uniformly across one cycle.
    res = np.cumsum((a - previous)[::-1, 0])[::-1] * dx / P
    flux[:, :-1] -= res
    end = previous[:, 0] - np.diff(flux.sum(axis=0)) * P / (samples * dx)
    assert abs(end - previous[:, 0]).max() < 1e-9
    bulk = flux[:, 0] / water[:, 0]
    num = (
        2
        / samples
        * np.dot(flux[:, 0], np.exp(-2j * np.pi * (np.arange(samples) + 0.5) / samples))
    )
    np.savez(SCR / f"rigter-{r.case}-sw{spacing}.npz", q=flux, h=previous[:, 0])
    return dict(
        case=r.case,
        dx=dx,
        n=n,
        samples=samples,
        sub=sub,
        periods=i + 1,
        mis=mis,
        dh=drift[0],
        dq=drift[1],
        drift=abs(res).max(),
        limit_hit=i == 119,
        q_mean_error=abs(flux[:, 0].mean() + r.Q / B),
        hmax=water.max(),
        hmin=water.min(),
        peak=abs(bulk).max(),
        flood=np.maximum(bulk, 0).mean() * P,
        amp=abs(num) / r.H,
        theory=abs(q[0]) / r.H,
        lag=np.angle(num / q[0], deg=True),
    )


def run(spacing):
    a, b = dataset()
    rows = []
    for r in b.itertuples():
        m = calculate(r, spacing, max(240, round(120000 / spacing)))
        print(r.case, m["periods"], round(m["amp"], 5), m["drift"], flush=True)
        rows.append(m)
    s = pd.DataFrame(rows)
    s.to_csv(HERE / f"rigter-depth{spacing}.csv", index=False)
    print(s[["mis", "dh", "dq", "drift", "q_mean_error"]].max(), flush=True)


if __name__ == "__main__":
    run(int(sys.argv[1]))
