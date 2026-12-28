# Independent math-review kernel upgrades, zero-allocation LayeredScratch (1.58x at 200 m), and unconfounded 2x2 Bay-Delta, Rotterdam, wave & sediment attribution (C61-C67)

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/math-review-kernel-fixes-and-unconfounded-attribution-c61-c67-20261209.html) · Whole-system quality assessment · 2026-12-09 · completed

Implemented and compiled ten mathematical, conservation, and solver-efficiency upgrades across fdmr-math, fdmr_plugins, fdmr_runner, and the WebAssembly viewer worker (wheel_biowaves_v4, sha256 87ab921c...), then executed unconfounded factorial attribution campaigns C61-C67. Fixing uniform-salinity preservation in step_shoal_capacitor ((10,10)->(10,10)), exact closed-form Ri-braked dispersion integration, consistent Ri-damped momentum entrainment, mesh-invariant centerline curvature drag, coupled N-reach Q/V sediment advection (1 - 2e^-1 exact 2-tank regression), and zero-allocation LayeredScratch workspace buffers cut DX = 200 m Rotterdam runtime by 36.7% (1.579x) at matched substeps (1.87e-12 m parity). Full 2x2 {750 m, 200 m} x {Picard, Safeguarded Anderson} Rotterdam tests proved mesh invariance (645.5 vs 648.0 mg/L) and 20.5x combined speedup (2,596.0 -> 126.7 s), while accepted-trial substep salt ledgers showed 48.1% of gross inward bottom salt transport enters on falling surface stage and spun-up harbours lower RMSE to 617.5 mg/L via 82.4% ebb salt return. In SF Bay-Delta, a continuity-exact transient branched reach with K_baro = 0 and Threemile Slough crossover (C64b/C64c) beat 1D on all four inland stations (-30.9%, 1,983.7 -> 1,370.0 uS/cm); matched compiled wave controls established U = 0 (0.4178 m SF, 0.4734 m Columbia) over collinear 1D Doppler; and combined wave-current bed shear plus flood ETM import cut Mallard turbidity RMSE by 42.8% (8.168 -> 4.676 NTU) at 1.14e-15 mass closure.

## Question

When each candidate physics closure and numerical accelerator is audited for exact conservation/constancy and tested against matched controls (2x2 grid x coupler, cold vs spun-up harbours, U = 0 vs collinear Doppler waves, Threemile crossover x SJR dispersion, and local shear vs flood ETM sediment import), which mechanisms genuinely improve accuracy and runtime?

## Method

Patched tidal_storage.rs, dispersion.rs, layered.rs, waves.rs, thermal.rs, anderson.rs, biology.rs, sediment.rs, fdmr-py/src/lib.rs, shoal.py, publish.py, format.ts, and worker.ts; verified check_seams.py (0 problems), cargo test --release -p fdmr-math (including exact 1 - 2e^-1 two-tank cascade test), and pytest (6/6).

Ran unconfounded factorials on 32-vCPU runpod-bay: C64/C64b/C64c (2x2 Threemile on/off x K_SJR 240/115 + M2 harmonic phase audit), C65/C65b (7-arm Rotterdam 2x2 grid x coupler + accepted-trial substep port_layers salt ledger), C66/C66b (matched compiled U = 0 vs Doppler wave ablation & travel-time residuals), and C67a/C67b (200 m CFL face ranking & 2x2 Mallard sediment budget).

## Measured

1,344 quarter-hour evaluation timestamps (384 spin-up steps excluded) across 5 USGS/CDEC Bay-Delta EC gauges and CDEC Mallard turbidity, 671 hourly NDBC wave pairs (46026->46237, 46029->46243), and 14 days of multi-depth Rijkswaterstaat Rotterdam chloride observations.

## Results

Solver efficiency & numerical fidelity (C65, C65b, C67a): LayeredScratch cut 200 m CPU time 36.7% (1.579x) with 0/24 floor activations and ~2e-12 parity; all-ports local-implicit CFL speedup is bounded by 1.998x (4.217 s junction port vs 8.425 s 27.2 m interior cell). Mesh-invariant curvature drag kept 200 m (648.0 mg/L) and 750 m (645.5 mg/L) within 2.5 mg/L across a 20.5x runtime reduction (2,596.0 -> 126.7 s), with 38.3 mg/L hourly AA-vs-Picard Lekhaven bottom trajectory difference.

Rotterdam mouth & harbour physics (C61, C65, C65b): Falling surface tide accounted for 48.1% (13.01e9 of 27.05e9 psu*m3) of gross inward bottom salt transport. Under corrected per-layer signed mouth fluxes (using native last_port_layers without restore overwrites), spun-up harbours lowered median RMSE to 617.5 mg/L (Beerenplaat calm 103 mg/L, Willmott 0.911) via 82.4% ebb salt return.

Bay-Delta salinity, bar waves & turbidity (C64b, C64c, C66b, C67b): Opening Threemile Slough improved 4-inland RMSE by -477.9 uS/cm at K_SJR = 240 and -327.9 uS/cm at K_SJR = 115, reaching 1,370.0 uS/cm (-30.9% vs 1D) and 3,274.8 uS/cm 5-station mean (< 3,280.1 1D). Continuity tidal excursion matched 97.5% of Mallard's 2,312.5 uS/cm M2 amplitude (+85.6 deg after flood Q), isolating -109.6 deg to standing-wave Q = -A dz/dt forcing. Matched U = 0 beat collinear Doppler on both bars, and combined wave-current shear + flood ETM import cut Mallard turbidity RMSE 42.8% (8.168 -> 4.676 NTU, Week 2 -35.2%).

## Physics

Constancy-preserving two-box exponential tidal-prism exchange, closed-form implicit Richardson-braked scalar integration, unified Ri-damped water/salt/momentum entrainment, mesh-invariant centerline curvature form drag, simultaneous coupled N-reach washload ODE integration, Bretherton-Garrett Doppler wave-action conservation, and continuity-consistent branched finite-volume estuarine salt and four-pool sediment budgets.

## Prediction

LayeredScratch reduces DX = 200 m CPU time 1.579x (6.674 -> 4.228 s) with 1.87e-12 m level parity, while port-only local-implicit CFL treatment is bounded at 1.998x (4.217 -> 8.425 s interior limit); Rotterdam 2x2 scores 648.0/648.0 mg/L at 200 m and 644.5/645.5 mg/L at 750 m (hourly AA-vs-Picard Lekhaven -7 m trajectory difference 38.31 mg/L vs 834 mg/L in C18), improving to 617.5 mg/L with corrected per-layer mouth flux and spun-up harbours; Bay-Delta 4-inland EC RMSE drops to 1,370.0 uS/cm (-30.9% vs 1D); U = 0 bar waves score 0.4178 m (SF) and 0.4734 m (Columbia); and Mallard 14-day turbidity RMSE drops from 8.168 to 4.676 NTU (-42.8%).

## Decision

Promote all ten verified kernel/viewer fixes, the K_baro = 0 transient branched inland reach (C64b), the DX = 750 m Safeguarded Anderson + corrected per-layer signed mouth + spun-up harbours configuration (v4_arm8), the U = 0 bulk bar-wave benchmark, and combined wave-current + ETM turbidity into main, and subject frozen candidates to untouched historical drought and winter-storm holdouts (C68-C69).

## Limitations

Tidally averaged Q in C64b captures 32.8% of Mallard intratidal M2 amplitude; coupling progressive-wave network Q(t) directly into TransientBranchedSalinity1D without double-counting K_tidal is the next intratidal step.

Collinear 1D Doppler over-steepens opposing ebb waves because unresolved 2D jet vorticity refracts wave rays outward.

## Reproduction

Inspect tools/validation/wave10_to_wave13_math_review_and_holdouts_20261209/RESULTS.md and evidence/c64*.json, c65*.json, c66*.json, cfl_rank_m2_phase_and_storm_turbidity.json.

## Record history

- 2026-12-09 · Compiled wheel_biowaves_v3 and wheel_biowaves_v4 and completed attribution campaigns C61-C67.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/math-review-kernel-fixes-and-unconfounded-attribution-c61-c67-20261209.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/math-review-kernel-fixes-and-unconfounded-attribution-c61-c67-20261209.json)
