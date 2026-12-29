"""O'Mahoney et al., 2024. One unforced measured control, two plots."""

from pypdf import PdfReader
from pathlib import Path
import os, hashlib
import numpy as np
import pandas as pd
from similarity import G, sal, measure
import fdmr_py as f

HERE = Path(__file__).resolve().parent
P = Path(os.environ["SCR"]) / "delft.pdf"
SHA = "c31259c03da398c1da0cc86272db76a89eba0f2ec703209ba35422202236cf16"
# Select the visually continuous solid line from several overlapping lines.
# Estimates are only for line identification. Values are read from both charts.
GUIDE = [
    0,
    0.09,
    0.28,
    0.45,
    0.68,
    0.81,
    0.77,
    0.66,
    0.50,
    0.33,
    0.26,
    0.29,
    0.39,
    0.52,
    0.65,
    0.72,
    0.67,
    0.58,
    0.47,
    0.35,
    0.30,
    0.36,
    0.44,
    0.55,
    0.65,
]


def extract():
    assert hashlib.sha256(P.read_bytes()).hexdigest() == SHA
    f = PdfReader(P)
    rows = []
    for page, name, x0, y0, x1, y1 in [
        (10, "/Im15", 167.5, 1287.5, 1680.5, 25.5),
        (11, "/Im17", 170.5, 1283.5, 1680.5, 26.0),
    ]:
        a = np.array(f.pages[page].images[name].image.convert("L"))
        for t, g in zip(range(0, 121, 5), GUIDE, strict=True):
            x = round(x0 + (x1 - x0) * t / 120)
            dark = np.where((a[:, x - 2 : x + 3] < 75).sum(1) >= 2)[0]
            values = [
                (y0 - y.mean()) / (y0 - y1)
                for y in np.split(dark, 1 + np.where(np.diff(dark) > 1)[0])
                if len(y) > 1
            ]
            value = min(values, key=lambda v: abs(v - g))
            assert abs(value - g) < 0.03, (page, t, g, value)
            rows.append(dict(t=t, chart=page + 5, dyed_fraction=value))
    raw = pd.DataFrame(rows)
    raw.to_csv(HERE / "delft-analysis.csv", index=False)
    b = raw.pivot(index="t", columns="chart", values="dyed_fraction")
    print("max redrawing deviation", abs(b[16] - b[15]).max())
    assert len(b) == 25 and abs(b[16] - b[15]).max() < 0.025
    return b.mean(axis=1)


def duration():
    a = np.arange(481) * 0.25
    # Equal well-mixed chambers, equal bidirectional exchange Q=BH/2 * 0.5 sqrt(g' H).
    # d eta /dt = Q/V (1 - 2 eta) with a fixed conservative inventory.
    initial = 0.25 * np.sqrt(0.02 * G * 0.40) / 1.2
    r = 0.5 * (1.0 - np.exp(-2.0 * initial * a))
    return pd.DataFrame(dict(t=a, gate=r))


def native(n, mode, scale=1.0, reverse=False, delta=0.02):
    B = 0.50 * scale
    H = 0.40 * scale
    dx = 2.40 * scale / n
    assert n % 2 == 0
    cells = [([0.0, H * 1.5], [B, B], [B, B + 3 * H], dx)] * n
    faces = [
        (i, i + 1, dx, 90.0, i - 1, i + 1 if i < n - 2 else -1) for i in range(n - 1)
    ]
    block = f.Layered(cells, faces, 0, layers=2, manning=0.025 * scale ** (1 / 6))
    s = sal(delta)
    for i in range(n):
        dense = (i < n // 2) != reverse
        if mode == "material":
            areas = [0, H * B] if dense else [H * B, 0]
            block.set_cell(i, areas, [0.0, s])
        elif mode == "flat":
            block.set_cell(i, [H * B / 2] * 2, [s if dense else 0.0] * 2)
        else:
            raise ValueError(mode)
    v0, m0 = block.totals()
    assert np.isclose(m0, s * H * B * dx * n / 2)
    x = np.arange(n) * dx + dx * 0.5
    dest = x < 1.2 * scale if reverse else x > 1.2 * scale
    rows = []
    for t, r, col, mixed, area, S, ve, se in measure(
        block, np.full(n, dx), x, max(s, 1.0e-10), 0.25 * np.sqrt(scale), 480
    ):
        m = dx * (area * S * s)[dest].sum() / m0
        rows.append(dict(t=t / np.sqrt(scale), gate=m, water=ve, salt=se, mixed=mixed))
    a = pd.DataFrame(rows)
    assert (
        a.water.max() < 1e-7
        and a.salt.max() < 1e-7
        and a.gate.between(-1e-7, 1 + 1e-7).all()
    )
    return a


def compute():
    _b = extract()
    table = []
    d = duration()
    d["task"] = "box"
    table.append(d)
    for m in ("flat", "material"):
        for n in [48, 96, 192]:
            a = native(n, m)
            a["task"] = m + str(n)
            print(m, n, a.gate.max(), a.t[a.gate.idxmax()], flush=True)
            table.append(a)
        for key, options in [
            ("reflect", dict(reverse=True)),
            ("scale", dict(scale=100.0)),
            ("weak", dict(delta=0.01)),
            ("strong", dict(delta=0.021)),
        ]:
            a = native(96, m, **options)
            a["task"] = m + key
            table.append(a)
    pd.concat(table).to_csv(HERE / "delft-layered.csv", index=False)


def review():
    b = extract()
    a = pd.read_csv(HERE / "delft-layered.csv")
    data = {key: g.reset_index() for key, g in a.groupby("task")}
    for path in sorted(HERE.glob("turn-delft-*-tracks.csv")):
        data[path.name.split("-tracks")[0][11:]] = pd.read_csv(path)
    rows = []
    for k, p in data.items():
        for lag in (0.0, 5.0):
            t = b.index.to_numpy(dtype=float)
            m = np.interp(t - lag, p.t, p.gate)
            # The gate opening interval is uncertain. Primary loss covers 10-120 seconds.
            v = m[2:] - b.values[2:]
            lo = np.maximum(0, abs(v) - 0.02)
            hi = abs(v) + 0.02
            rows.append(
                dict(
                    model=k,
                    wait=lag,
                    rmse=np.mean(v * v) ** 0.5,
                    low=(lo @ lo / len(v)) ** 0.5,
                    high=(hi @ hi / len(v)) ** 0.5,
                    first=m[1:9].max(),
                    first_s=t[1:9][m[1:9].argmax()],
                    minimum=m[9:13].min(),
                    second=m[13:18].max(),
                    second_s=t[13:18][m[13:18].argmax()],
                    late=m[18:23].min(),
                )
            )
    q = pd.DataFrame(rows)
    q.to_csv(HERE / "delft-scores.csv", index=False)
    print(q[q.wait == 0].round(3).to_string(index=False))
    for m in ["flat", "material"]:
        print(
            m, "reflected", np.max(abs(data[m + "reflect"].gate - data[m + "96"].gate))
        )


if __name__ == "__main__":
    import sys

    if sys.argv[1] == "build":
        compute()
    else:
        review()
