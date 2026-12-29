"""Delft salinity flume, SI prototype values from the data appendix only."""

import hashlib, os, re, unicodedata
from pathlib import Path
import numpy as np
import pandas as pd
from pypdf import PdfReader
from scipy.linalg import solve_banded
from scipy.integrate import quad

HERE = Path(__file__).resolve().parent
SCR = Path(os.environ["SCR"])
PAPER = "https://repository.tudelft.nl/file/File_2aa49ae9-355d-4a69-95ea-150ffdabcd8d"
SHA = "d1321896c9df1b17332ceb700cf0e1daff24e9df972a06f1ad401aeb600ac67d"
G = 9.81
B = 430.0
P = 44700.0
OM = 2 * np.pi / P


def dataset():
    file = SCR / "tidalflume.pdf"
    assert hashlib.sha256(file.read_bytes()).hexdigest() == SHA
    p = PdfReader(file)
    lines = unicodedata.normalize("NFKC", p.pages[109].extract_text()).splitlines()
    assert any("44700" in l for l in lines)
    # Table A.1 is the experimental source. The length- and density-series
    # singletons are in the last (maximum) column. Check the original layout.
    out = []
    series = None
    for line in lines:
        if line.startswith(
            (
                "Tidal amplitude",
                "Bed roughness C",
                "Water depth",
                "Flume length",
                "River discharge",
                "Density difference",
            )
        ):
            series = line.split()[0]
        if not re.match(r"^\d+ 0,|^\d+ [12],", line):
            continue
        case, *nums = line.replace(",", ".").split()
        vals = [float(x) for x in nums]
        if len(vals) == 7:
            assert int(case) in (18, 31, 32)
            vals.insert(6, np.nan)
        assert len(vals) == 8
        w, c, h, length, q, d, lo, hi = vals
        ref = (w, c, h, length, q, d) == (0.8, 60.0, 13.82, 114662.0, 949.0, 0.0215)
        if series == "Water" and ref:
            assert case == "1"
        out.append(
            dict(
                case=4 if ref else int(case),
                printed=int(case),
                series=series,
                W=w,
                C=c,
                H=h,
                L=length,
                Q=q,
                delta=d,
                Lmin=lo,
                Lmax=hi,
            )
        )
    a = pd.DataFrame(out)
    assert len(a) == 40 and sum(a.case == 4) == 6
    assert (
        a[a.case == 4].drop(columns=["series", "printed"]).drop_duplicates().shape[0]
        == 1
    )
    b = a.drop_duplicates("case")
    assert set(b.case) == set(range(1, 36)) and b.Lmin.isna().sum() == 3
    assert (b.Lmax < b.L).all()
    return a, b


def drag(u, a):
    # First harmonic coefficient of (u+a cos t)|u+a cos t|.
    z = np.divide(-u, a, out=np.full_like(a, 2.0), where=a > 1e-12)
    t = np.arccos(np.clip(z, -1, 1))
    v = np.sin(t)
    term = u * u * v + u * a * (t + v * np.cos(t)) + a * a * (v - v**3 / 3)
    slope = (
        np.divide(4 * term, np.pi * a, out=np.zeros_like(a), where=a > 1e-12) - 2 * u
    )
    return np.where(np.abs(z) >= 1, 2 * abs(u), slope)


def wave(r, n, friction=True):
    # x points upstream from an imposed sea elevation. Unit-width discharge
    # is positive on flood. River inflow is steady at the reflecting end.
    dx = r.L / n
    u = -r.Q / B / r.H
    a = np.zeros(n + 1)
    for iteration in range(100):
        gam = G / (r.C**2 * r.H) * drag(u, a) if friction else np.zeros(n + 1)
        k = G * r.H / (1j * OM + gam) / dx
        k[-1] = 0
        k[0] *= 2
        rhs = np.zeros(n, dtype=complex)
        rhs[0] = r.W * k[0]
        h = np.zeros((3, n), complex)
        h[1] = k[1:] + k[:-1] + 1j * OM * dx
        h[0, 1:] = -k[1:-1]
        h[2, :-1] = -k[1:-1]
        eta = solve_banded((1, 1), h, rhs)
        q = -k * np.diff(np.r_[r.W, eta, eta[-1]])
        w = abs(q) / r.H
        if max(abs(a - w)) < 2.0e-9:
            break
        a = 0.45 * a + 0.55 * w
    else:
        raise ArithmeticError("drag iteration failed")
    mis = max(abs(1j * OM * eta * dx + np.diff(q)))
    assert mis < 2e-7
    return eta, q, mis, iteration


def flood(u, v):
    # Mean current is -u. Integrate the positive interval of v cos(t)-u.
    if v <= u:
        return 0.0
    t = np.arccos(u / v)
    return 2 * (v * np.sin(t) - u * t) / OM


def tests():
    for u in (0.0, -0.01, -0.6):
        for a in (0.0, 0.05, 0.33, 0.7, 1.4):
            d = drag(u, np.array([a]))[0]
            if a:
                c = (
                    quad(
                        lambda x: (
                            (u + a * np.cos(x)) * abs(u + a * np.cos(x)) * np.cos(x)
                        ),
                        0,
                        2 * np.pi,
                        epsabs=1e-11,
                    )[0]
                    / np.pi
                    / a
                )
                assert abs(d - c) < 1e-6
    assert flood(0.2, 0.1) == 0 and abs(flood(0.0, 0.5) - 1 / OM) < 1.0e-9
    r = dataset()[1].iloc[0].copy()
    r.L = 100.0
    eta, q, _, _ = wave(r, 128, False)
    assert abs(abs(q[0]) / (r.L * r.W * OM) - 1) < 1.0e-5
    k = OM / np.sqrt(G * r.H)
    for length in [90000.0, 130000.0, 160000.0]:
        r.L = length
        theory = 1j * OM * r.W * np.tan(k * r.L) / k
        errors = []
        for n in [256, 512, 1024]:
            eta, q, _, _ = wave(r, n, False)
            errors.append(abs(q[0] / theory - 1))
        print(length, k * r.L, errors, flush=True)
        assert errors[-1] < 3.0e-6 or abs(np.cos(k * r.L)) < 0.01
        assert errors[-1] < errors[0] / 12 and errors[-1] < 1.0e-3


def main():
    tests()
    a, b = dataset()
    a.to_csv(HERE / "rigter-settings.csv", index=False)
    rows = []
    for r in b.itertuples():
        n = round(r.L / 250)
        eta, q, mis, i = wave(r, n)
        x, y, _, _ = wave(r, n * 2)
        uf = r.Q / B / r.H
        ut = abs(q[0]) / r.H
        exc = flood(uf, ut)
        # For a pure displacement the maximal reach is the maximal positive
        # excursion and the lower limit is the mouth. This is a scale only.
        rows.append(
            dict(
                case=r.case,
                cells=n,
                Uf=uf,
                Ut=ut,
                phase=np.angle(q[0], deg=True),
                full_excursion=2 * ut / OM,
                positive=exc,
                storage_volume=2 * abs(q[0]) * B / OM,
                flood_volume=exc * B * r.H,
                amplification=abs(eta[-1]) / r.W,
                cycle_fresh=r.Q * P,
                iterations=i,
                max_residual=mis,
                refinement=abs(y[0] / q[0] - 1),
                dmax=exc - r.Lmax,
                dmin=-r.Lmin,
                drange=exc - (r.Lmax - r.Lmin),
                dcenter=0.5 * (exc - r.Lmax - r.Lmin),
            )
        )
        np.savez(SCR / f"rigter-{r.case}.npz", eta=eta, q=q)
    a = pd.DataFrame(rows)
    a.to_csv(HERE / "rigter-wave.csv", index=False)
    print(len(a), a.iloc[3].round(5))
    print(a[["max_residual", "refinement"]].max())
    print(a[["dmin", "dmax", "drange", "dcenter"]].abs().mean())


if __name__ == "__main__":
    main()
