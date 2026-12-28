# Berger-Colella flux-register Local Time-Stepping v2 and Rotterdam 3-layer coupled Anderson AA(m=3) speedup (C18)

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/ltsv2-anderson-coupled-speedup-c18-20261208.html) · Numerical solvers and performance · 2026-12-08 · completed

Resolved C1-E's static-halo multi-rate LTS mass drift via Berger-Colella conservative flux-register refluxing (Suite C18-A, M=8 across 144 multi-scale estuary cells) and benchmarked Anderson Acceleration AA(m=3) with tidal secant port-flow warm-start inside fdmr_plugins.layered.Coupled on the real 2026-09-05 Rotterdam 3-layer PortSplitMinmod network (Suite C18-B, #201). Berger-Colella flux registers reduced multi-rate water mass drift from 38.95% to 3.15e-16 (1.24e15x improvement) and salt drift from 53.63% to 2.29e-15 while cutting salinity RMSE vs global fine stepping by 45.7%. On real Rotterdam 3L Coupled at tight tol=1e-3, AA(m=3) + secant warm-start cut coupled sub-evaluations by 40.8% (2,069 -> 1,225), delivering a 1.694x wall speedup (126.9 -> 74.9 s) with 0 fallbacks and 3.47 mm node-stage parity, while cutting unconverged port mass carry by 87.2% (2,623 -> 335 m3) at default tol=1e-2.

## Question

Does Berger-Colella conservative flux-register refluxing eliminate C1-E's multi-rate LTS border mass drift, and does Anderson Acceleration AA(m=3) with secant port-flow warm-start accelerate real Rotterdam 3-layer Coupled fixed-point iterations without degrading stage or chloride parity (#201)?

## Method

Tested M=8 multi-rate subcycling (dt_coarse=32 s, dt_fine=4 s) over 72 simulated hours on a 144-cell tidal narrows corridor comparing global fine dt=4 s, C1 static-halo LTS v1, and Berger-Colella flux-register LTS v2.

Implemented AndersonCoupled (m=3 regularized least-squares Anderson mixing + 2nd-order tidal secant warm-start Q_n ~ 2*Q_{n-1} - Q_{n-2} + exact owed/carry volume accounting) on 288 coupled 300-s steps of Rotterdam 3L PortSplitMinmod (2026-09-05).

## Measured

Exact boundary-flux water/salt conservation residuals, global-fine reference trajectories, sub-solver invocation counts, wall-clock runtime, port volume carry-over residuals, and Rotterdam 1D/3L stage & Lekhaven chloride parity.

## Results

LTS v2 vs LTS v1: water mass drift dropped from 0.3895 to 3.147e-16; salt mass drift dropped from 0.5363 to 2.294e-15; salinity RMSE vs global fine fell 45.71% (11.29 -> 6.13 psu).

Rotterdam 3L Coupled (tight tol=1e-3, max_iter=8): sub-evaluations fell 40.79% (2,069 -> 1,225; 7.18 -> 4.25 iters/step), wall time dropped from 126.86 s to 74.88 s (1.694x speedup), max port carry dropped 50.0% (456.1 -> 227.9 m3), max |dz| = 0.00347 m, 0 fallbacks.

Rotterdam 3L Coupled (default tol=1e-2, max_iter=4): max port carry dropped 87.23% (2,622.8 -> 334.9 m3) at 1.01x wall parity.

## Physics

Berger-Colella interface flux registers restore machine-precision conservation (3.1e-16 water, 2.3e-15 salt) across M=8 coarse/fine time-step boundaries; AA(m=3) + secant tidal extrapolation accelerates strongly coupled 1D-3L ports.

## Prediction

Delivers 1.694x real Rotterdam 3L wall-clock speedup (-40.8% sub-evaluations, 3.5 mm stage parity) at tight tol=1e-3 and -87.2% lower port carry error at default tol=1e-2; LTS v2 achieves exact conservation and -45.7% salinity error vs LTS v1.

## Decision

Promote Anderson AA(m=3) + tidal secant warm-start into python/fdmr_plugins/layered.py Coupled.step (#201); implement Berger-Colella flux-register LTS inside compiled Rust fdmr-math rather than Python loops.

## Limitations

In pure Python, M=8 fine-loop interpreter overhead offset coarse cell savings (6.79 s vs 5.53 s vectorized numpy global fine), confirming LTS v2 must be compiled in Rust.

Under rapid salinity front reversals at Lekhaven, different port convergence tolerances shift instantaneous bottom Cl- (~834 mg/L RMS difference between loose Picard carry and tight AA trajectory).

## Reproduction

python3 tools/validation/ltsv2_anderson_coupled_speedup_c18_20261208/run_c18.py

## Record history

- 2026-12-08 · Pre-registered ltsv2-anderson-coupled-speedup-c18-20261208 prior to execution.
- 2026-12-08 · Completed LTS v2 flux-register verification (3.1e-16 drift) and Rotterdam 3L Anderson AA benchmark (1.694x speedup).

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/ltsv2-anderson-coupled-speedup-c18-20261208.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/ltsv2-anderson-coupled-speedup-c18-20261208.json)
