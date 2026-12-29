"""Rigid side-basin chain. Two layers with compensating exchange from storage.
The entrance at the left is open across the full width. The back wall is sealed.
"""

from dock_run import series, inputs, sources, sample, score, HERE, SCR, L, B, T, np, pd
from pathlib import Path


def pools(seq, arm, dt=2.0, height=0.11, count=60):
    mid, sea, h = series(seq, dt, height)
    n, cap, contrast = arm
    dx = L / n
    reservoir = sea.mean()
    top = np.full(n, reservoir)
    bed = top.copy()
    rem = 0.0
    fluxerr = 0.0
    minimum = 10.0
    maximum = 0.0
    high = 0.0
    z = np.zeros((len(mid), 7))
    for trip in range(count):
        prev = np.r_[top, bed]
        total0 = (top + bed).sum() * 0.5 * B * dx * h[0]
        tot = 0.0
        for j, s in enumerate(sea):
            before = 0.5 * h[j] * B * dx
            after = 0.5 * h[j + 1] * B * dx
            t = 0.5 * (h[j] + h[j + 1])
            # Tidal flow is imposed exactly by storage continuity at each face.
            tidal = (h[j + 1] - h[j]) / dt * B * dx * np.arange(n, -1, -1.0)
            x = 0.5 * (top + bed)
            delta = contrast * (np.r_[s, x[:-1]] - x)
            u2 = 0.25 * 9.81 * t * abs(delta)
            if cap:
                u2 = np.maximum(0.0, u2 - (tidal[:-1] / (B * t)) ** 2)
            ex = np.r_[0.5 * B * t * np.sign(delta) * np.sqrt(u2), 0.0]
            a, b = 0.5 * tidal - ex, 0.5 * tidal + ex
            vertical = a[:-1] - a[1:] - (after - before) / dt
            fluxerr = max(
                fluxerr, max(abs((b[:-1] - b[1:] + vertical) - (after - before) / dt))
            )

            def adv(flow, c):
                return (
                    np.maximum(flow, 0) * np.r_[s, c]
                    + np.minimum(flow, 0) * np.r_[c, 0.0]
                )

            ua = adv(a, top)
            ub = adv(b, bed)
            tot += (ua[0] + ub[0]) * dt
            pair = np.where(vertical > 0, top, bed) * vertical
            top = (top * before + (ua[:-1] - ua[1:] - pair) * dt) / after
            bed = (bed * before + (ub[:-1] - ub[1:] + pair) * dt) / after
            # Convective adjustment only where upper water is denser.
            overturn = top > bed
            top[overturn] = bed[overturn] = 0.5 * (top[overturn] + bed[overturn])
            low = min(top.min(), bed.min())
            peak = max(top.max(), bed.max())
            minimum = min(minimum, low)
            maximum = max(maximum, peak)
            for u, v in [(a, vertical), (b, -vertical)]:
                high = max(
                    high,
                    float(
                        np.max(
                            np.maximum(u[1:], 0)
                            + np.maximum(-u[:-1], 0)
                            + np.maximum(v, 0)
                        )
                        * dt
                        / before
                    ),
                )
            assert low >= 0 and peak <= 8.000001 and high < 1.0
            z[j] = [
                1000 * a[0],
                1000 * b[0],
                0.5 * (top[-1] + bed[-1]),
                top[n // 2],
                bed[n // 2],
                0.5 * (top.mean() + bed.mean()),
                top[-1],
            ]
        drift = abs(prev - np.r_[top, bed]).max()
        rem = max(rem, abs((top + bed).sum() * 0.5 * B * dx * h[-1] - total0 - tot))
        if trip > 4 and drift < 1.0e-6:
            break
    assert rem < 1.0e-9 and fluxerr < 1.0e-10
    return (
        mid,
        sea,
        z,
        dict(
            cycles=trip + 1,
            drift=drift,
            residual=rem,
            water_residual=fluxerr,
            min_s=minimum,
            max_s=maximum,
            cfl=high,
        ),
    )


def run(settings):
    data = inputs()
    field = sample()
    for n in settings:
        rows = []
        for dt in (2.0, 1.0):
            for cap, f, name in [
                (False, 0.00075, "head"),
                (True, 0.00075, "limited"),
                (False, 0.0, "passive"),
            ]:
                for c in ["m26", "m27", "j16", "j18"]:
                    record = score(
                        pools, data, field, c, name, (n, cap, f), dict(dt=dt)
                    )
                    print(
                        n,
                        dt,
                        name,
                        c,
                        record["cycles"],
                        round(record["salinity"], 3),
                        flush=True,
                    )
                    rows.append(record)
        pd.DataFrame(rows).to_csv(HERE / f"dock-pools{n}.csv", index=False)


if __name__ == "__main__":
    import sys

    run(list(map(int, sys.argv[1:])))
