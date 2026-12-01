"""Candidate entrainment and interfacial-friction laws refitted to the
Rječina's surveys (#179): Krvavica, Travaš and Ožanić 2016
(ref:krvavica2016efm), Table 1 (p. 13: 22 steady surveys, observed) and Table
2 (p. 16: fitted λi and computed numbers), averaged along the wedge.

Their equations (32) and (33) print no coefficient, so they are refitted
here, in log space, and their scatter reported. Grubert's law and the
Arita-Jirka law, as quoted by them, are scored against the same rows:
- **Grubert** (1990, ref:grubert1990, as quoted in Krvavica et al. 2016, p. 19):
  E = 2.4 Ri*^(-3/2) Ri^(1/2), Ri* = Ri/λ, so E = 2.4 λ^(3/2)/Ri, with
  λ = (2λi + λb)/2. Valid 3.5 < Ri < 20.
- **Krvavica et al.'s (32):** E ∝ Ri^-2 λ^(5/2) (p. 20).
- **Stratification over shear** (p. 19, Fig. 11): E against N²/(u*²/ν)², u*² = λi Δu².
- **Krvavica et al.'s (33):** λi ∝ (Re Ri³)^0.9 (p. 21).
- **Arita and Jirka** (1987, ref:arita1987, as quoted in Krvavica et al. 2016,
  eqs. 29-30, p. 15): λi = 0.076 (1 − Ri/√(Ri² + 0.25²)) + (2/Re)(z1/δu),
  δu/z1 = (500/Re)^(1/2) + 0.25/√(Ri² + 0.25²) [1 − (500/Re)^(1/2)], with
  their bulk Ri (eq. 4) and Re (eq. 2).
- **λi against E:** Arita and Jirka take λi = 2E; the Rječina gives λi/E ≈ 2.8 (p. 21).

E = we/Δu (Table 2). The tables are in `rjecina_tables.json`, transcribed from
the paper's pages (the owner's captures, 1 Dec 2026). The transcription is
checked by λi = (u*/Δu)² on every row of Table 2.

    python tools/validation/salt_wedge/rjecina.py
"""

from __future__ import annotations

import json
import math
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent


def rows() -> list[dict]:
    d = json.loads((HERE / "rjecina_tables.json").read_text(encoding="utf-8"))
    t1 = {r["nr"]: r for r in d["table1"]}
    return [{**t1[r["nr"]], **r} for r in d["table2"]]


def r2(y: np.ndarray, f: np.ndarray) -> float:
    """The share of the variance of log y the law explains."""
    ly, lf = np.log(y), np.log(f)
    return float(1 - np.sum((ly - lf) ** 2) / np.sum((ly - ly.mean()) ** 2))


def fit_power(x: np.ndarray, y: np.ndarray, exponent: float | None = None) -> tuple[float, float, float]:
    """y = c x^b in log space (b given or fitted): (c, b, R² of log y)."""
    lx, ly = np.log(x), np.log(y)
    if exponent is None:
        b, a = np.polyfit(lx, ly, 1)
    else:
        b, a = exponent, float(np.mean(ly - exponent * lx))
    return float(math.exp(a)), float(b), r2(y, np.exp(a) * x**b)


def arita_jirka(ri: float, re: float, ri_c: float = 0.25) -> float:
    """λi by Arita and Jirka's law as Krvavica et al. 2016 quote it (eqs. 29-30)."""
    s = math.sqrt(ri * ri + ri_c * ri_c)
    du_z1 = math.sqrt(500.0 / re) + ri_c / s * (1.0 - math.sqrt(500.0 / re))
    return 0.076 * (1.0 - ri / s) + (2.0 / re) / du_z1


def main() -> dict:
    rs = rows()
    g = lambda k: np.array([r[k] for r in rs], dtype=float)  # noqa: E731
    lam_i, lam_b, du, us, e, re, ri = g("lambda_i"), g("lambda_b"), g("du"), g("u_star"), g("E"), g("Re"), g("Ri")
    n2, nu = g("N2"), g("nu")
    check = np.max(np.abs((us / du) ** 2 / lam_i - 1))
    lam = (2 * lam_i + lam_b) / 2
    out = {"rows": len(rs), "transcription_check_max_rel_err_lambda_i": round(float(check), 3)}
    grubert = 2.4 * lam**1.5 / ri
    out["grubert"] = {"form": "E = 2.4 lambda^1.5 / Ri", "R2_log": round(r2(e, grubert), 2),
                      "median_ratio_law_over_observed": round(float(np.median(grubert / e)), 2)}
    c, b, rr = fit_power(lam**2.5 / ri**2, e, 1.0)
    out["eq32"] = {"form": "E = c Ri^-2 lambda^2.5", "c": float(f"{c:.3g}"), "R2_log": round(rr, 2)}
    x = n2 / (us**2 / nu) ** 2
    c, b, rr = fit_power(x, e)
    out["stratification_over_shear"] = {"form": "E = c (N2 / (u*^2/nu)^2)^b", "c": float(f"{c:.3g}"), "b": round(b, 3),
                                        "R2_log": round(rr, 2)}
    c, b, rr = fit_power(re * ri**3, lam_i, 0.9)
    out["eq33"] = {"form": "lambda_i = c (Re Ri^3)^0.9", "c": float(f"{c:.3g}"), "R2_log": round(rr, 2)}
    c, b, rr = fit_power(re * ri**3, lam_i)
    out["eq33_free_exponent"] = {"form": "lambda_i = c (Re Ri^3)^b", "c": float(f"{c:.3g}"), "b": round(b, 3), "R2_log": round(rr, 2)}
    aj = np.array([arita_jirka(a, b_) for a, b_ in zip(ri, re)])
    out["arita_jirka"] = {"lambda_i_range": [float(f"{aj.min():.2g}"), float(f"{aj.max():.2g}")],
                          "median_ratio_law_over_fitted": round(float(np.median(aj / lam_i)), 2), "R2_log": round(r2(lam_i, aj), 2)}
    out["lambda_i_over_E"] = {"median": round(float(np.median(lam_i / e)), 2), "range": [round(float((lam_i / e).min()), 2),
                                                                                       round(float((lam_i / e).max()), 2)]}
    return out


if __name__ == "__main__":
    res = main()
    (HERE / "rjecina_fits.json").write_text(json.dumps(res, indent=1) + "\n", encoding="utf-8")
    print(json.dumps(res, indent=1))
