# Split-dispersion PortSplitMinmod scalar transport and Richardson-braked parallel-lane confluences

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/portsplit-minmod-coupled-lanes-20261208.html) · Bay and coastal interfaces · 2026-12-08 · completed

Reserving symmetric diffusive exchange V_adv = V - (e_L + e_R) before advective minmod reconstruction plus an IEEE-754 1-ULP interior margin on outflow ports cuts prescribed-carrier L2 error by 39.2-42.6% under dispersion, passes 423/423 coupled Gate runs (34.67M audit checks, 0 fallbacks), and pairs cleanly with Munk-Anderson Richardson-damped lateral lane exchange (#279, #282).

## Question

Can split-volume advective reconstruction keep second-order slope limiting active when longitudinal dispersion and open-port flow reversals are present without breaking coupled Picard convergence or mass conservation, and does Bulk-Richardson lateral damping reproduce parallel unmixed tidal/river lanes?

## Method

Implement `TransportScheme::PortSplitMinmod` in `fdmr_math::layered`, reserving diffusive face exchange volumes `e_L + e_R` before limiting linear slopes on `V_adv = V - (e_L + e_R)` and reconstructing outflow ports from the interior upwind cell.

Stress-test across 24 prescribed-carrier Rust benchmarks (Suite 1A), 423 coupled 4- and 8-layer Gate runs spanning dispersions {0, 8, 25} m and 45 zero-dye passivity pairs (Suite 1B), 32 two-lane Golden Gate runs (Suite 1C), and 6 two-lane 50-km Manaus confluence runs (Suite 1D).

Diagnose and repair a Run-1 IEEE-754 1-ULP rounding stall in `partition_outflow_port` (`(2*ci/v_adv)*v_adv/2` rounding 1e-22 below zero on steep plume fronts) by enforcing `max_half = min(ci, |c1 - ci|) * (1 - 128*EPSILON)` while preserving the Run-1 pre-fix receipt.

## Measured

Suite 1A (n = 64, dt = 5 s, disp = 8.0 m): `LimitedLinearMinmod` triggered 100% dispersion fallback to `DonorCell`, whereas `PortSplitMinmod` recorded 0 dispersion fallbacks and reduced L2 scalar error by 42.47% (uniform moving water), 42.57% (stretched moving water), 41.84% (uniform reversing open port), and 39.19% (stretched reversing open port), with mass closure <= 1.49e-8 and zero undershoot.

Suite 1B (423 coupled Gate runs, 34,665,840 `audit.py` checks): E1 v2 completed and passed 423/423 runs (`max_iter = 14`), with `invalid_partition_fallback = 0` across all 282 candidate runs and `0.0` velocity/salt difference across all 45 zero-dye pairs.

Suites 1C & 1D: Bulk-Richardson Munk-Anderson damping (`E_eff = E_t (1 + 3.33 Ri)^(-1.5)`) reduced lateral turbulent mixing 777x-823x in stratified Golden Gate lanes (`water_closure_err <= 4.27e-4 m3`, `dye_closure_err <= 5.12e-13 kg`, isothermal `Ri = 0` control `damp = 1.0`) and stretched Manaus mixing length 3,327.1x (`0.976` contrast at 50 km; `0.865` with gravitational lock-exchange tilting).

## Results

Eliminated the silent 100% fallback of `LimitedLinearMinmod` to `DonorCell` under positive dispersion while sharpening coupled Gate dye peak retention (e.g. `tide_top-l4-dt60` at 8 m: 91.23 kg retained in Gate vs. 71.58 kg for `DonorCell`/`LimitedLinearMinmod`).

Verified that an explicit `1 - 128*f64::EPSILON` positivity margin is mandatory for piecewise-linear outflow-port flux continuity inside fixed-point baroclinic Picard loops.

## Physics

Operator-consistent split-volume advection-dispersion donor budget (`V_adv = V - (e_L + e_R)`) combined with UNESCO+SSC Bulk-Richardson Munk-Anderson transverse mixing suppression and lateral gravitational lock-exchange slumping.

## Prediction

Synthetic and idealized geometry verification only (`prediction_verdict: not-evaluated` on live field forecast origins until coupled to regional Rotterdam and SF Bay-Delta gauges in Campaigns C2 and C4).

## Decision

Queue `PortSplitMinmod` (#282) and `Block::transverse_exchange` (#279) for live-model integration (PR #283), and advance to field multi-depth sensor validation in Campaign C2.

## Limitations

Coupled wall-clock time per 47-case slice increases from 32.53 s (`DonorCell`) to 39.65 s (`PortSplitMinmod`), motivating Anderson Acceleration (#285).

Suites 1C and 1D use idealized rectangular parallel-lane bathymetry rather than surveyed harbour or confluence cross-sections.

## Reproduction

Compile `source-e1` (`cargo test --release -p fdmr-math --features layered layered::limited_transport_tests`, 11/11 passing) and run `python tools/validation/portsplit_coupled_lanes/run_e1.py`.

Compare `evidence/summary.json` against the preserved pre-fix archive `summary_pre_ulp_fix.json` on `fdmr-compute-32vcpu`.

## Record history

- 2026-12-08 · Run 1 (536.23 s) passed 24/24 prescribed cases but exposed 39 coupled Picard stalls traced 100% to 1-ULP floating-point rounding in `partition_outflow_port`.
- 2026-12-08 · Added `1 - 128*f64::EPSILON` margin and completed E1 v2 (559.49 s): 423/423 coupled Gate runs and 38 parallel-lane runs passed with 0 failures; filed #282 and updated #279.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/portsplit-minmod-coupled-lanes-20261208.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/portsplit-minmod-coupled-lanes-20261208.json)
