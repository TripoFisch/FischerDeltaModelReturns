# Multi-region mixing and salt-wedge validation (Rhine, Maryland, Rjecina, Columbia vs. SSCOFS) and zero-allocation solver speedups

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/multiregion-mixing-math-speedup-c1-20261208.html) · Whole-system quality assessment · 2026-12-08 · completed

Across four non-California geographies and three math kernels, bank-gated 2-zone groyne storage cuts held-out Nederrijn-Lek dye RMSE by 30.9% (#284), physical roughness n = 0.020-0.024 beats NOAA 3D SSCOFS on 4/4 Columbia stations (#201), viscous-stratified Re*Ri^3 salt-wedge closures generalize across 22 Rjecina surveys (#179), leave-one-river-out pool-riffle storage cuts Maryland dye RMSE by 26.5% (#200), and zero-allocation parallel Saint-Venant (8.89 s vs. 12 s HYDRO, 0.0 drift) + Anderson AA(3) (2.80x) accelerate compute (#285) while falsifying naive 1-border LTS.

## Question

Do Sturgeon's reduced-order lateral/vertical mixing closures generalize across non-California rivers and estuaries against field measurements and 3D operational models, and can zero-allocation linear algebra plus fixed-point acceleration speed up network and baroclinic solves without sacrificing accuracy?

## Method

Suite C1-A (Rhine 1991 Rhodamine WT spill): Implement exact detailed-balance near-bank groyne exchange (`parcel::reach_arrivals_bank_storage`), calibrate solely on Waal (86.78 km), and evaluate blind on held-out Nederrijn-Lek (81.48 km, 80,000 parcels).

Suite C1-B (Maryland 9 USGS dye releases across Monocacy, Conococheague, Antietam): Run strict 3-fold Leave-One-River-Out cross-validation of effective pool width `W_eff = max(W_bridge, Q/(D*U))` and shear-gated dead-zone storage `beta = c*(U/u*)^(-p)`.

Suite C1-C (Rjecina Estuary, Croatia): Run 22-fold Leave-One-Survey-Out cross-validation comparing zero-fit Arita-Jirka/Grubert, pure-Ri Munk-Anderson, and viscous-stratified `Re*Ri^3` / `N^2/(u*^2/nu)^2` laws across 22 hydrographic salt-wedge surveys.

Suite C1-D (Columbia + Willamette CUDEM network): Fetch completed historical 2026-11-28..12-07 observations from NOAA CO-OPS (NAVD88), USACE CWMS Bonneville Dam, 8 USGS tributaries, and NOAA 3D SSCOFS (FVCOM) station nowcasts (`1,681` matched 6-min readings/station after 48-h spin-up) across Manning n in {0.038, 0.028, 0.024, 0.020, 0.018} plus a 2-lane/4-layer mouth salt-wedge simulation.

Suite C1-E (Math Shootout): Benchmark zero-allocation `saint_venant::Workspace` + `Banded::solve_interleaved` + `std::thread::scope` + step-damped Newton (`max_dz = 0.35 m`), `Anderson AA(m=3)` on 4-layer `CoupledColumns`, and 1-border Local Time-Stepping (LTS).

## Measured

Rhine held-out Nederrijn-Lek: `shape_rmse` fell from `0.11123` (no storage) and `0.06779` (1-lane uniform storage, peak `+0.223 d` late, skew `0.901`) to `0.04682` (`-30.9%`), with peak error `+0.063 d`, centroid error `+0.0134 d`, and skew `1.161` vs. `1.183` measured.

Maryland 3-river LORO: Mean shape RMSE fell from `0.2111` (Elder) and `0.2014` (Deng default, spread ratio `0.736`) to `0.1480` (`-26.5%`, spread ratio `1.009`), improving all 4 low-flow releases (`U/u* < 2.6`) by 20-58% while raising 4 high-flow cases by `0.0017-0.0286`.

Rjecina 22-fold LOSO: `lambda_i = c*(Re*Ri^3)^b` achieved `loso_R2_log = 0.8463` (vs. `-0.7206` Arita-Jirka), `E = c*(N^2/(u*^2/nu)^2)^b` achieved `loso_R2_log = 0.6878` (vs. `-0.9381` Grubert and `-0.1819` Ri-only), and 2-layer pycnocline thickness `h1` achieved `0.081 m` MAE (`R2 = 0.9605`).

Columbia Estuary (`1,681` matched 6-min pairs/station, `Q = 4,524.7 m3/s`, solved in `0.44 s`): Median centered tidal RMSE dropped from `0.2505 m` (`n = 0.038`) to `0.1029 m` (`n = 0.024`, raw NAVD88 RMSE `0.3563 -> 0.1781 m`) and `0.0790 m` (`n = 0.020`), beating NOAA 3D `SSCOFS` (`0.1524 m`) and harmonic tide (`0.1825 m`) at all 4/4 stations (Astoria `0.0757 vs 0.1603 m`, Skamokawa `0.1071 vs 0.1754 m`, Longview `0.0744 vs 0.1338 m`, St. Helens `0.0823 vs 0.1444 m`).

Math Speedout: 551-channel, 482-node, 2,755-point 14-day Delta solve dropped from `13.06 s` to `11.55 s` (1T) and `8.89 s` (4T, beating 12.0 s Fortran HYDRO by 26%) with `0.0 m` and `0.0 m3/s` bitwise parity; `Anderson AA(m=3)` cut `CoupledColumns` evaluations `2.89x` (`2,081 -> 720`, `2.80x` wall speedup); naive 1-border LTS conserved mass (`5.71e-16`) but degraded step-front L2 error (`0.0400` vs `0.00034`).

## Results

Bank-confined dead-zone exchange, physical Columbia bed roughness (`n = 0.020-0.024`), zero-allocation parallel `saint_venant::Workspace`, and `Anderson AA(m=3)` all produce verified gains with clean conservation/parity.

Static-halo 1-border Local Time-Stepping is falsified for steep fronts without time-interpolated halo buffers and is held back from promotion.

## Physics

Detailed-balance near-bank dead-zone shear exchange, pool-riffle low-flow cross-sectional volume + shear-gated storage, viscous-stratified salt-wedge interfacial closure, CUDEM 1D tidal-river momentum balance, and zero-allocation Schur-complement Newton / Anderson fixed-point acceleration.

## Prediction

Out-of-sample retrospective hindcast improvements verified on held-out Nederrijn-Lek dye, leave-one-river-out Maryland dye, 22-fold Rjecina surveys, and 4/4 Columbia River NOAA stations against 3D SSCOFS; local high-flow Maryland residual storage harms and ungauged-tributary Columbia NAVD88 mean bias remain (`prediction_verdict: mixed`).

## Decision

Promote #284 (bank-gated groyne storage), #285 (`saint_venant::Workspace` + `Anderson AA(3)`), and #201 (Columbia `manning = 0.022-0.024`) to the Development queue; add a `U/u* >= 3.5` cutoff follow-up on #200; reject naive 1-border LTS.

## Limitations

At `n = 0.020` on the Columbia, upstream mean NAVD88 bias reaches `-0.24` to `-0.29 m` because ungauged lower tributaries (Washougal, Kalama, Clatskanie; #218) are omitted; `n = 0.024` balances tidal wave accuracy (`0.1029 m`) with minimum raw NAVD88 RMSE (`0.1781 m`).

In Maryland high-flow releases (`U/u* > 3.5`), residual `beta = 0.009-0.055` slightly increases shape RMSE by `0.002-0.028` unless gated off by a high-velocity-head switch.

The 551-channel speed benchmark uses synthetic loopy Delta geometry; live DSM2 runs with 87 Python gate-rule callbacks will also benefit from batching Python-Rust gate evaluations.

## Reproduction

Build `source-c1` (`python build_c1.py`, running `cargo test --release -p fdmr-math saint_venant::tests`, 25/25 passing) and run `python tools/validation/multiregion_mixing_speed_c1/run_c1.py`.

Inspect `tools/validation/multiregion_mixing_speed_c1/evidence/summary.json` for all 5 suite outputs and per-station/per-case harm tables.

## Record history

- 2026-12-08 · Completed 5-suite Campaign C1 execution (103.55 s) on fdmr-compute-32vcpu; filed #284 and #285 and posted verified receipts to #201, #200, and #179.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/multiregion-mixing-math-speedup-c1-20261208.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/multiregion-mixing-math-speedup-c1-20261208.json)
