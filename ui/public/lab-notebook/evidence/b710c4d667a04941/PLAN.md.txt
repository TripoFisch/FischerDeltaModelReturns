# Native Gate midpoint integration

Declared before running the new native implementation or examining its results.
Baseline: `f4b5909b3ab81164af39ea74e095f84c468c292e`.

The candidate is an opt-in, fixed-coefficient pressure/continuity method for a
wet, rectangular, homogeneous single layer. It is not the full stratified Gate
or an offshore circulation model. Production defaults remain unchanged.

## Pure operator

Replay every one of the 21 unique graphs in the frozen
`gate_midpoint_accuracy/inputs/mapping.json` (all 30 original identities).
For each graph and its exact initial state, compare native trials at
0.001, 0.0625, 0.125, 0.5 and 1 second with the independent dense Python
midpoint solve. Check endpoints, signed face/source/external amounts,
original-matrix residual, continuity, momentum and boundary/source work.
Use the original prescribed forcing at each trial midpoint. Then replay the
unchanged adaptive Python controller with only its pure graph solve replaced
by the Rust call, over the exact frozen output times. Compare with the exact
semidiscrete reference and retain every refusal. The graph with no active
faces is separately tested as newly supported, not part of the old cohort.

## Native solver and passive dye

Use the actual Layered block and its new research entrypoint. Compare closed
4 km by 500 m by 40 m rectangular channels at dx 500, 250 and 125 m, starting
with amplitude 0.0001 m in the highest discrete cosine elevation mode and zero
velocity. Run 600 s with public exchanges of 30 and 60 s. Compare the current
default and candidate against the exact fixed-coefficient semidiscrete mode.
Report weighted state error and energy drift; the default also retains its
nonlinear terms, so this is not an isolated time-integrator comparison.

Repeat the original one-layer finite-column dye setup from
`gate_coupling_prototype`: 4 km channel, 500 m width, 40 m depth, 20/80 million
m2 owner areas, 0.5 m sinusoidal external water forcing with period 44,712 s,
100 kg initially in the central quarter, two cycles. Use dx 500 m with
exchange 120/60/30 s, and dx 250/125 m at 60 s. Include still, zero-dye and
constant-concentration controls. For this homogeneous pressure-only comparison
set Manning/interfacial/entrainment/exchange/instability/dispersion to zero for
both methods. Preserve the original conservative finite-owner iteration,
tolerances, maximum iterations and failure behavior. Do not transplant a
coefficient or tune the forcing after results. Freeze the candidate norm from
the declared 0.5 m forcing scale if that explicit API is available; otherwise
record the actual fixed initialization rule. No evolving error-normalization.

Record accepted-time coverage, all failures and rollback state, donor budget,
water/salt/dye closure, gross inward/outward port amounts, final owner masses,
current RMS/max differences and exchange/grid sensitivity. Gross recrossings
are not unique parcels. Never claim better flushing solely from more export.
Save/restart and nested owner rollback must include the research clock and
budget. Constant concentration must survive changing water volume. No result
is discarded when the controller or owner iteration refuses to advance.

## Observations

Re-run the complete frozen Gate ADCP operator-ladder scoring and its independent
checks on compute. Preserve all 32 transects and all support failures, panels,
and harms. The new pressure-only single-layer native solver cannot represent
the observed vertical profiles; report it as unsupported for that comparison.
No new observational gain is claimed from unchanged source-current scores or
manufactured invariants. No historical crossing forcing is fabricated.

## Admission and resources

Original numerical behavior must retain its exact default witness. Run native
unit/binding tests, feature-on/off checks and focused integration regressions.
Keep first-run failures, frozen source hashes, raw arrays and independent
metric checks in the lab notebook. Tests use isolated research directories on
`bay-model`; all jobs remain within aggregate 8 CPU / 22 GiB / zero swap.
Per numerical job: 2 CPU, 4 GiB, one numerical thread, maximum two hours.
Merge tested code and evidence to main before any official deployment. The
experimental entrypoint stays opt-in even if its verification succeeds.
