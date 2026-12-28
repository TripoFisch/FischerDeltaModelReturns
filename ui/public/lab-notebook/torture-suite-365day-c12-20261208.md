# Adversarial 365-day continuous operated-gate run and 6-part extreme numerical torture suite (C12)

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/torture-suite-365day-c12-20261208.html) · Verification & coupling · 2026-12-08 · completed

Executed a 6-part adversarial numerical torture suite across compiled Rust SaintVenant, 2D semi-implicit Flooded, and 2-layer Layered (PortSplitMinmod) in ~3.5 s total: (1) 365-day continuous 105,120-step looped tidal network with 544 active gate toggles and a 3,113 m3/s Day-83 storm (2.23 s, 26.9 sim-years/min, 0 Newton stalls, 0 NaNs), (2) 2D dry-sandbar flash-flood bore wetting/re-drying (min volume 0.0 m3), (3) instantaneous 3,382 -> 0 m3/s 12-gate slam into a vegetated 2D relief basin, (4) 0.72 m ice-jam blowout jave surge wave (450.1 m3/s), (5) head-on 16,500 m3/s AR + +3.0 m storm surge in 2L PortSplitMinmod (0.0 TVD overshoot, 0 invalid-partition fallbacks), and (6) +/-1 to +256 ULP IEEE-754 boundary perturbation fuzzing (max stage diff <= 1.2e-14 m). All 6/6 passed.

## Question

Do compiled Rust SaintVenant, 2D Flooded, and 2-layer PortSplitMinmod remain strictly positive, TVD-bounded, Lipschitz-continuous, and stall-free under 365-day operated-gate cycling and 5 extreme shock/wetting-drying/ULP tests?

## Method

Ran 105,120 consecutive 300-s steps (365 days) of a 7-channel looped tidal network with active seasonal flood-gate throttling (544 operations) and three atmospheric-river peaks up to 3,112.8 m3/s (including an explicit Day-83 storm).

Tested dry-sandbar (+1.85 m bed above +0.40 m water) 10 -> 950 -> 25 m3/s flash-flood bore wetting/drying in 2D Flooded, instantaneous 3,381.7 -> 0 m3/s 12-gate slam with vegetated 2D weir relief, and 0.717 m ice-jam rupture jave wave.

Collided a 16,500 m3/s river flood with a +3.00 m king tide + storm surge + 21.6 m/s gale wind in 2-layer Layered (PortSplitMinmod), and fuzzed boundary stages by +/-1, +16, and +256 IEEE-754 ULPs across flood-ebb gate reversals.

## Measured

Newton solver stall/exception count, NaN/Inf count, minimum 2D cell volume, post-slam gate leak, TVD salinity min/max bounds and transport_audit fallback counters, and max stage/flow divergence per ULP boundary shift.

## Results

All 6/6 torture suites passed in ~3.5 s: the 365-day operated-gate network completed in 2.23 s (~27 sim-years/min) with 0 stalls and 0 NaNs; 2D flash-flood bore maintained min_volume = 0.0 m3 across 21 -> 323 wetted cells.

12-gate slam arrested 3,381.68 m3/s to 0.0 m3/s in one step (peak stage 2.331 m, relieving 2.63 Mm3 into vegetated 2D storage); ice-jam blowout generated a clean 450.1 m3/s (+0.172 m downstream) jave surge.

2-layer PortSplitMinmod preserved S in [0.0, 33.9676] psu (0.0 overshoot above 34.0 psu, 0 invalid-partition or donor-budget fallbacks) under 16,500 m3/s + 3.0 m surge, and +/-1..+256 ULP boundary shifts perturbed stage by <= 1.20e-14 m.

## Physics

Supported: semi-implicit 1D/2D volume positivity, gate shock damping, PortSplitMinmod TVD bounds [0, 34 psu], and machine-epsilon (1e-15..1e-14 m) IEEE-754 ULP perturbation stability verified across all 6 torture regimes.

## Prediction

Numerical verification and long-horizon stability certification (6/6 adversarial tests passed; no observational forecast claim).

## Decision

Retain as a fast (~3.5 s) regression & numerical torture benchmark for CI / release gating.

## Limitations

Torture 1 used a 7-channel representative looped delta topology so 105,120 steps execute in ~2.2 s; full 551-channel 365-day runs scale linearly (~3.8 minutes on 4 threads via saint_venant::Workspace from C1-E).

## Reproduction

python3 tools/validation/torture_suite_365day_c12_20261208/run_c12.py

## Record history

- 2026-12-08 · Pre-registered torture-suite-365day-c12-20261208 prior to execution.
- 2026-12-08 · Completed all 6 adversarial torture tests (6/6 passed) with full 9-parameter standing gate controls.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/torture-suite-365day-c12-20261208.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/torture-suite-365day-c12-20261208.json)
