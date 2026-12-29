"""An ensemble of flow-weighted clocks over a single front evolution.

No sharp-bank eddy is inferred. Each streamline samples the SAME buoyancy
calculation at a different age. A phase-smearing diagnostic only.
"""

from lyon_plane import Plane, binning
from lyon import INFO, DIST, labels, here
import pandas as pd, numpy as np, sys
from scipy.special import ndtri


def speeds():
    for cv in (0.0, 0.2, 0.4):
        for pts in [1] if not cv else [2, 9, 27, 81, 243]:
            if pts == 2:
                vel = np.array([1 - cv, 1 + cv])
            else:
                s = np.sqrt(np.log1p(cv**2))
                vel = np.exp(s * ndtri((np.arange(pts) + 0.5) / pts) - 0.5 * s * s)
                vel /= vel.mean()
            q = vel / pts
            assert abs(q.sum() - 1) < 1e-12 and np.all(vel > 0)
            np.testing.assert_allclose(sum(q / vel), 1.0, atol=1.0e-11)
            yield int(round(100 * cv)), pts, vel, q


def integrate(m, n, k):
    w, h, u, q1, q2, a, b, _, _, rho = INFO[m]
    f = q2 / (q1 + q2)
    coeff = 0.4 / 6 * h * 0.05 * u * k
    tank = Plane(w, h, n, 9.81 * abs(rho), coeff + 1.0e-6, coeff + 1.5e-9, ratio=2.0)
    flip = rho > 0
    tank.fill(w * (1.0 - f if flip else f), mirror=flip)
    C = binning(20, tank.shape[0])
    H = binning(3, n)
    clocks = []
    outputs = {}
    for j, x in DIST.items():
        if j == 1 and m != "mars" or j == 45 and m != "octobre":
            continue
        for cv, s, v, flux in speeds():
            key = j, cv, s
            outputs[key] = np.zeros((3, 20))
            clocks.extend((x / u / y, key, wt) for y, wt in zip(v, flux))
    emax = 0.0
    for t, key, q in sorted(clocks):
        if t > tank.t + 1.0e-8:
            tank.advance(t)
        assert abs(t - tank.t) < 1.0e-6
        y = H @ tank.c[::-1, :] @ C.T
        if flip:
            y = 1 - y
        emax = max(emax, abs(y.mean() - f))
        assert emax < 1.0e-8 and y.min() >= -1.0e-6 and y.max() <= 1.000001
        outputs[key] += q * y
    print(m, n, k, tank.n, tank.cfl, emax, flush=True)
    for (j, cv, s), y in outputs.items():
        assert abs(y.mean() - f) < 1.0e-8
        for l in range(3):
            for c in range(20):
                yield dict(
                    month=m,
                    section=j,
                    tier=l,
                    bin=c,
                    sigma=cv,
                    pts=s,
                    k=k,
                    n=n,
                    err=emax,
                    cfl=tank.cfl,
                    source=y[l, c],
                )


if __name__ == "__main__":
    n = int(sys.argv[1])
    k = float(sys.argv[2])
    rows = [r for m in labels for r in integrate(m, n, k)]
    pd.DataFrame(rows).to_csv(here / f"dispersed-{n}-{int(k * 100)}.csv", index=False)
