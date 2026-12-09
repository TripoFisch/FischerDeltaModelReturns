# Campaign C18: Berger-Colella Flux-Register `LTS v2` & Production Rotterdam 3-Layer Coupled `Anderson AA(m=3)` (#201)

- **Commit:** `26b1f89414baa32bcbad9a8e5b8a919b3fb65869`
- **Suite C18-A (Berger-Colella Conservative Flux-Register Multi-Rate `LTS v2`, `144` cells, step ratio `M = 8`):** Eliminated `C1-E` static-halo `LTS v1` border mass leakage, slashing water mass drift by **`1.24 x 10^15x` (`38.95% -> 3.15e-16`)** and salt mass drift by **`2.34 x 10^14x` (`53.63% -> 2.29e-15`)**, while cutting multi-rate salinity RMSE vs global fine stepping by **`45.71%`** (`11.29 -> 6.13 psu`) and stage RMSE by **`17.98%`**.
- **Suite C18-B (Production `AndersonCoupled AA(m=3)` + Tidal Secant Warm-Start on Real Rotterdam 3-Layer `PortSplitMinmod`, `288` storm-tide macro-steps on `2026-09-05`):**
  - At **tight tolerance `tol = 1e-3, max_iter = 8`**: cut coupled `Layered+SaintVenant` sub-evaluations by **`40.79%` (`2,069 -> 1,225` evals, `7.18 -> 4.25` iters/step)**, achieving a **`1.694x` real wall-clock speedup (`126.86 -> 74.88 s`)**, halving final port mass carry (`456.1 -> 227.9 m3`), **`0` fallbacks**, and **`max |dz| = 3.47 mm` (`0.003474 m`)** across all 1D network nodes!
  - At **loose default `tol = 1e-2, max_iter = 4`**: cut unconverged port water-carry residual by **`87.2%` (`2,622.8 -> 334.9 m3`)** at identical wall time (`63.37 -> 62.89 s`).
