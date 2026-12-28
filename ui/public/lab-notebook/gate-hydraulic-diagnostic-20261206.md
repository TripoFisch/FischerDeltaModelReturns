# Gate hydraulic timing: unstable step cycles and the limits of retiming

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/gate-hydraulic-diagnostic-20261206.html) · Bay and coastal interfaces · 2026-12-06 · completed

Repeating clipped native steps explain the retained 125 m / 30 s hydraulic oscillation. Equal partition sharply reduces that error, but a frozen changing-clock control still grows. All controls and failures are retained; production defaults remain unchanged.

## Question

Why does the fine-grid layered Gate develop alternating hydraulic errors despite inventory closure and individual CFL compliance, and does equal partition provide a general repair?

## Method

Freeze five mechanism hypotheses and seven synthetic replays before outcomes. Instrument actual native step durations, pressure/advection terms, tridiagonal coefficients, velocities and requested/accepted water flux without changing baseline arithmetic.

Compare coupled and prescribed fine-boundary replays on the identical 201 timestamps from 0 through 12000 seconds. Keep the 89424-second terminal interval separate. Treat the fine run as a numerical reference, not truth.

Predict the spatial gravity-wave mode and cycle amplification before new replays. Independently check the ordered pressure-kick/continuity-drift matrix product and raw native identities.

Freeze a broader validation matrix after the first diagnosis: unique periodic modes 3/11/15, changing exchange intervals/CFL, varying depth, a stratified lake, wet/dry release, reversing ports, two new finite-column configurations and an explicitly exposed full-duration continuation.

## Measured

Seven initial cases, 21 standalone controls including fine references, six new coupled variants and one exposed full-duration continuation all complete. All 21 standalone inventory/positivity/CFL audits and all seven later coupled raw-budget audits pass; physical/stability checks have failures.

An untouched baseline binary and diagnostic-default binary match all state and port arrays over 600 seconds. Trace-enabled/default checks match bitwise. The full original 89424-second replay matches every retained scientific endpoint bitwise.

128 Rust math tests and strict math/Python Clippy pass. Eight independent Python tests include finite-value and tamper guards for offline reproduction.

197 raw files are preserved losslessly in 76 public gzip-wrapped fragments, each below 8 MB, with joined-archive and individual member hashes. Failed launcher and static-check attempts are retained.

## Results

Before outcomes, the initial homogeneous fixed-boundary calculation predicts mode 27, cycle radius 1.059157668 per 30 seconds and growth 0.001915798/s. Mode 27 is observed dominant in both the coupled and prescribed-boundary baselines. Actual early growth is about 0.00126/s, smaller than the simplified prediction; omitted friction, advection and changing state prevent an exact rate claim.

On identical 0–12000-second support, coupled velocity RMS error falls from 0.0340027 to 0.0000589166 m/s under equal partition. Prescribed-boundary error falls from 0.0333361 to 0.0000234133 m/s. Finite-column iteration is therefore not necessary for the original oscillation.

The exposed equal replay through 89424 seconds reduces velocity RMS error from 0.0556225 to 0.000329123 m/s. The two new coupled cases show smaller reductions, and all 15/60/half-CFL controls remain in the report.

Equal partition is not a general variable-clock repair. A pre-run prediction for the repeated 17/37/53/11-second clock gives periodic mode-15 growth 0.000644807/s. That small mode grows in the unchanged mode-11 native control at approximately 0.000650/s over the reported late interval.

The baseline stratified lake fails stillness, reaching 2.066 m/s and 5.577 m level/interface change; equal partition passes that specific still-water control. An untrimmed concentration error at almost zero water volume remains reported and is explained by a separately labeled post hoc inventory analysis.

Equal partition retains substantial phase and amplitude error, including a 2.69-fold peak initial-mode amplitude in the high-frequency periodic control. Conservation and suppression of one growing mode do not establish hydraulic accuracy.

## Physics

Each native step can satisfy its CFL bound while a repeating unequal-step product amplifies a short gravity mode. A common linear-energy or equivalent variable-step stability property is needed. The separate neutral-interface control also matches its small centered-water transport amplification; it does not explain the large gravity-mode anomaly by itself.

## Prediction

No observed currents, regional forecasts or spill outcomes were scored. All references are synthetic or previously exposed numerical calculations.

## Decision

Keep the trace and equal-partition controls behind the research-only hydraulic-diagnostics feature, with production defaults unchanged. The next proposed work is a separate fixed-coefficient barotropic midpoint prototype with a common-energy proof; it is not implemented in this record.

## Limitations

The initial cycle prediction assumes homogeneous fixed depth and fixed boundary levels, omitting friction, momentum advection, changing depth and finite-column response. Its predicted rate exceeds the observed early growth.

Prescribed fine-boundary replays do not provide responsive basin physics. Homogeneous pressure and horizontal-water trace identities are not general stratified, windy or vertically mixed identities.

The lake concentration explanation and additional mode-15 amplitude accounting are post hoc diagnostics. They neither trim the original scores nor create a new held-out native case.

An equal schedule has no general changing-clock stability guarantee. A midpoint energy proof for fixed positive coefficients would not automatically extend to nonlinear depth, stratification, wet/dry limiting or external work.

The scalar reconstruction candidate is separate. Combined integration with another numerical change requires its own parity and tests.

## Reproduction

Run python tools/validation/gate_hydraulic_diagnostic/reproduce.py to restore every raw byte, verify all archive/member hashes, and rerun the frozen independent NumPy audits in a new temporary directory. No native simulation or network access is required.

Download every file linked below with its relative package path, including all 76 evidence fragments. Use --quick for complete byte verification without numerical rescoring; --output names a new restoration directory.

Run python -m unittest discover -s tools/validation/gate_hydraulic_diagnostic -p test*.py -v. Exact native build/export commands and resource receipts are in the package and source archives.

## Record history

- 2026-12-06 · Created an isolated managed worktree from commit 48d8caff. Root approved both finite plans before their native outcomes; corrected periodic aliasing before execution. No production installation, default change or scalar-candidate code was introduced.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/gate-hydraulic-diagnostic-20261206.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/gate-hydraulic-diagnostic-20261206.json)
