"""Fourier audit of the release internal-face formula in a periodic reach.

No junction or observation here. Use time-integrated velocity and the same
piecewise-constant flow for the reference and finite-volume evolution.
"""

from timeclock import clock_table, kernel, HERE
import numpy as np, pandas as pd


def pair():
    rows = []
    for name, (t, align, f) in clock_table.items():
        for elapsed in (0.1, 0.5, 2.0, 5.0):
            for n in [8, 16, 32, 64]:
                # Unequal volumes. The exact nonzero decay rate is 1.5.
                dt = elapsed / n
                a = np.array([1.0, 0.0])
                B = np.array([[1.0, -1.0], [-1.0, 1.0]])
                M = np.diag([1.0, 2.0])
                for i in range(n):
                    a = np.linalg.solve(M + t * dt * B, (M - (1.0 - t) * dt * B) @ a)
                err = a[0] - a[1] - np.exp(-1.5 * elapsed)
                assert a.min() >= -1e-12 and abs(a @ [1.0, 2.0] - 1.0) < 1e-11
                rows.append((name, elapsed, n, err))
    pd.DataFrame(rows, columns=["arm", "elapsed", "steps", "error"]).to_csv(
        HERE / "two-cell-clock.csv", index=False
    )


def run(n, speed, distort, L):
    G = len(clock_table)
    theta, aligned, factor = [
        np.asarray(a)[:, None] for a in zip(*clock_table.values())
    ]
    T = 12.4206012 * 3600
    freq = 2 * np.pi / T
    # Two cycles at a clock close to five minutes exactly aligned with tide.
    d = T / 150
    dx = 24000 / n
    k = 2 * np.pi / 24000.0
    x = (np.arange(n) + 0.5) * dx

    def shape(x, D):
        return (
            1.0
            + 0.48 * np.sinc(1.0 / n) * np.exp(-D * k * k) * np.cos(k * x)
            + 0.18 * np.sinc(3.0 / n) * np.exp(-9 * D * k * k) * np.sin(3 * k * x)
        )

    c = np.tile(shape(x, 0), (G, 1))
    lap = 4.0 * np.sin(np.pi * np.fft.rfftfreq(n)) ** 2
    previous = c.copy()
    error = np.zeros(G)
    mass = error.copy()
    usage = np.zeros(G, dtype=int)
    moved = 0.0
    diff = 0.0
    for i in range(300):
        angle = freq * d
        u = (
            speed
            * (
                (np.cos(i * angle) - np.cos((i + 1) * angle))
                + 0.5 * distort * (np.sin((i + 1) * 2 * angle) - np.sin(i * 2 * angle))
            )
            / angle
        )
        D = abs(u) * L
        moved += u * d
        diff += D * d
        count = factor * np.maximum(
            1,
            np.ceil(
                (abs(u) / dx + 2 * D * np.where(aligned, 1.0, 1.0 - theta) / dx**2)
                * d
                / kernel.COURANT
            ),
        ).astype(int)
        usage += count[:, 0]
        adv = u * d / (count * dx)
        lam = D * d / (count * dx**2)
        if abs(u) < 1.0e-15:
            continue
        for j in range(int(count.max())):
            z = c if u > 0 else c[:, ::-1]
            jump = np.roll(z, -1, axis=1) - z
            r = np.divide(
                np.roll(jump, 1, axis=1),
                jump,
                out=np.zeros_like(jump),
                where=np.abs(jump) > 1.0e-12,
            )
            flux = (
                abs(adv) * (z + 0.5 * (1.0 - abs(adv)) * kernel._limiter(r) * jump)
                - (1.0 - theta) * lam * jump
            )
            explicit = z + np.roll(flux, 1, axis=1) - flux
            new = np.fft.irfft(np.fft.rfft(explicit) / (1.0 + theta * lam * lap), n=n)
            c = np.where(j < count, new if u > 0 else new[:, ::-1], c)
        mass = np.maximum(mass, abs(c.mean(1) - 1))
        error = np.maximum(
            error, np.sqrt(np.mean((c - shape(x - moved, diff)) ** 2, axis=1))
        )
        assert c.min() >= 0 and c.max() < 2 and mass.max() < 1.0e-9
    assert abs(moved) < 1.0e-6 and (speed or np.array_equal(c, previous))
    expected = shape(x - moved, diff)
    rat = np.fft.rfft(c, axis=1)[:, 1] / np.fft.rfft(expected)[1]
    for j, key in enumerate(clock_table):
        yield dict(
            speed=speed,
            distortion=distort,
            length=L,
            n=n,
            method=key,
            steps=usage[j],
            ratio=abs(rat[j]),
            offset=np.angle(rat[j]) / k,
            worst=error[j],
            rms=np.sqrt(np.mean((c[j] - expected) ** 2)),
            mass=mass[j],
            attenuation=np.exp(-diff * k * k),
        )


if __name__ == "__main__":
    pair()
    rows = [
        x
        for n in [48, 96, 192, 384]
        for s, d in [(0.0, 0.0), (0.65, 0.0), (0.65, 0.33)]
        for L in [0.0, 75.0, 300.0]
        for x in run(n, s, d, L)
    ]
    pd.DataFrame(rows).to_csv(HERE / "oscillator.csv", index=False)
