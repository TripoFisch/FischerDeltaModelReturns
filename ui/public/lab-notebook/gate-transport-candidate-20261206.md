# Gate scalar transport: a conservative limited-linear candidate

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/gate-transport-candidate-20261206.html) · Bay and coastal interfaces · 2026-12-06 · completed

A fixed opt-in minmod candidate reduces error in all 96 manufactured groups. All 94 coupled runs pass accounting gates and preserve original baseline arrays; altered density feedback and hydraulic sensitivity remain. Production donor-cell defaults are unchanged.

## Question

Can one bounded scalar reconstruction reduce the artificial spreading exposed by the donor-cell controls without altering accepted water, losing scalar mass, or changing the default solver?

## Method

Freeze one minmod swept-water-volume partition, source and independent scorer before outcomes. Use the actual scalar kernel with independent salt and dye slopes, preserving the accepted-water and vertical-exchange laws.

Run all 24 prescribed-carrier cases for both schemes: three grid spacings, two advective Courant numbers, constant and reversing currents, same and opposing layers, smooth and discontinuous profiles, and nine common times.

Retain all-step inventory and decision summaries plus whole-grid actual booking witnesses on the first and last step of each T/8 interval. Independently reconstruct outgoing and retained scalar amounts using trapezoidal integration.

Keep the donor-cell Fourier recurrence as a strict baseline gate; score both schemes against identical analytic periodic cell averages. Preserve all 96 group and 768 individual-time signed comparisons.

After those gates pass, run the unchanged 42-case coupled cohort per scheme plus five zero-dye density copies each. Retain all 94 histories and report 39 refinement comparisons per scheme without mixing the independent hydraulic scheduling diagnostic.

## Measured

All 48 manufactured cases pass 4,126,192 accuracy/support/carrier checks and 8,895,488 booking checks. All 288 raw files are retained and hash-verified.

Every baseline step and snapshot CSV matches the preceding donor-cell experiment byte-for-byte. A separate public native API witness matches 7,795 float records over 85 dynamic steps against untouched baseline source.

The full layered suite passed 26 tests; final focused candidate/observer checks, strict Clippy and formatting pass. Twenty-four independent Python scorer/audit tests pass. Later binding and legacy API/coupling tests pass all 30 checks.

Clean download-only reproduction reran every manufactured check and compared 113,849 retained report values, with maximum floating difference 4.66e-10 within the declared reproduction tolerance.

All 94 coupled runs complete and pass 7,703,520 independent budget checks. All 707 original baseline scientific arrays agree bitwise.

Clean download-only coupled reproduction verifies 393 raw/source-result files and 44 original reference files, then reproduces all 94 audits and all 78 descriptive sensitivity comparisons. All 5,287,712 compared report values agree exactly.

A separately frozen warmed runtime audit retains 54 samples with every timed interval above 1.07 s. All default final-state/port hashes and workload substep counts agree; source/compiler/binary/machine hashes are retained.

The actual notebook-generated download closure also passes: 165 URL/hash-verified files assembled into a fresh directory reproduce all manufactured, coupled and unit-separated sensitivity reports. This is distinct from earlier clean folders assembled directly from original package files.

## Results

All 96 grouped common-time RMS relative-L1 errors fall 17.99–80.67% (median 45.74%); concentration errors fall 15.56–78.73% (median 37.98%). No individual-time L1, concentration RMS or maximum-concentration-error harm occurs across all 768 panels.

After a reversing cycle at Courant 0.002, dye outside the original 1 km patch falls from 69.19% to 59.49% at 500 m, 60.08% to 42.01% at 250 m, and 48.31% to 25.84% at 125 m. These remaining errors are substantial.

At 125 m, dye beyond a further 250 m buffer falls from 29.26% to 8.36%. Reversing smooth-profile common-time RMS relative L1 falls from 0.0860551 to 0.0166315.

Maximum per-layer dye drift is 2.00e-12 kg and water drift is zero. Salt drift is at most 1.55e-5 psu m³ against layer inventories up to 1.2e9 psu m³.

Dye has 13,350,556 nonzero reconstructions and 1,220,964 zero-slope decisions. All 14,571,520 salt decisions are zero slope. No unsupported fallback occurs in the wet periodic controls; separate native tests exercise those paths.

Coupled retention changes are not accuracy measurements. At 125 m and 7.5 s, final channel dye changes from 97.140 to 99.935 kg; the anomalous 30 s case changes from 88.149 to 99.409 kg. The hydraulic scheduler and its anomaly remain unchanged.

Non-density candidate/baseline velocity differs by at most 3.84e-11 m/s; stratified salt-density feedback changes velocity by up to 0.370 m/s. No improvement is inferred from this material behavior change.

All 10 zero-dye pairs have exactly zero velocity and basin level/interface/salinity differences. Two-layer 60 s cases change Picard iteration counts by at most one; actual residuals remain public.

Coupled accepted steps record 5,433,172 port, 18,462 dry-stencil and 648 floating-budget fallbacks per scalar. Counts/fractions for all 47 candidate runs are retained, including density cases with nearly dry donors.

At 125 m, exchange-step changes 60→30 s and 30→15 s still change velocity by about 0.277 and 0.275 m/s under both selectors. All 78 signed sensitivity comparisons remain available; unlike manufactured controls these have no exact truth reference.

Median default/untouched wall ratios are 1.0188 and 1.0112 in homogeneous and stratified channels; opt-in ratios are 1.4425 and 1.3923. Junction ratios are noisy (untouched 1.08–1.96 s; opt-in 1.43–2.61 s), so no junction speed claim is made. No default optimization or numerical parameter changed.

## Physics

Joint donor partitions use the same accepted water and identical booked face amount for both owners. Limited slopes reduce artificial spreading without changing the carrier in these controls. Real geometry, moving layers, ports and density feedback require separate validation.

## Prediction

No observations or forecasts were scored. Reduced error against manufactured exact solutions is not measured spill, salinity or current skill.

## Decision

Keep donor cell as production default. Retain the candidate as explicit opt-in research: exact manufactured accuracy improves, coupled accounting passes, but observed skill, physical mixing and hydraulic accuracy are not established.

## Limitations

Prescribed carriers bypass momentum and cannot establish hydraulic time order or repair the separate clipped-step instability.

Port-adjacent, dry, ambiguous and junction-buffer donors fall back; configured nonzero dispersion selects the original horizontal update. Their higher-order accuracy is unsupported.

Full intermediate fields are retained only on the fixed witness schedule. Other steps have producer summaries; the independent audit does not claim otherwise.

Altered salt can change subsequent density forcing. Dye is physically passive, but its tolerance can affect coupled Picard termination; zero-dye copies must report iteration and boundary-residual effects.

Clone/save/restore continuation is supported; disk restart is not claimed. No real Gate lateral structure, physical mixing or observed skill is established.

Original mixed-unit aggregate RMS is not a physical norm, and a mean across owners can cancel redistribution. The separate post-outcome decomposition retains each owner and each water/salt/dye port direction with its own units for all 78 sensitivity comparisons.

Runtime includes Python/native conversion and return construction. It is not kernel-only or production throughput, and the benchmark binaries predate any combined hydraulic-source integration.

## Reproduction

Follow DOWNLOAD.md for two self-contained file trees: python reproduce.py verifies all manufactured controls; python reproduce_coupled.py verifies all coupled histories, baseline identity and sensitivity reports. No checkout, native extension or network is needed.

Run python -m pytest --import-mode=importlib tools/validation/gate_transport_candidate in a checkout. Native binding tests explicitly skip unless the isolated candidate extension is selected.

Each failed preparation, exact source archive, compiled binary identity and capped execution command is retained. Failed test expectations and lint/environment failures are distinguished from numerical outcomes.

## Record history

- 2026-12-06 · Frozen native candidate and invariant protocol before the first build; retained initial counter-expectation, lint and environment failures without changing the fixed numerical limiter.
- 2026-12-06 · Completed all 48 fixed-carrier cases and local plus clean download-only reproduction. Began a separately frozen 94-run coupled comparison using untouched baseline and candidate private extensions, with unchanged hydraulics and defaults.
- 2026-12-06 · Completed all 94 separately frozen coupled runs, preserved every case and fallback, then reproduced all budgets, 707 original baseline arrays and 78 numerical sensitivity reports in a clean download-only directory. Default remains donor cell.
- 2026-12-06 · Added the separately frozen warmed default/opt-in runtime audit, preserving all 54 samples and noisy junction ranges. No production numerical changes or default promotion.
- 2026-12-06 · Verified the actual generated notebook manifest/download names after the generator added plain-text log/SHA support. All three scientific reproduction commands pass in a fresh download-only directory.
- 2026-12-06 · Added a read-only review of remaining moving-geometry, open-port, density-feedback and runtime questions. Proposed controls remain future work; frozen experiments and production defaults are unchanged.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/gate-transport-candidate-20261206.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/gate-transport-candidate-20261206.json)
