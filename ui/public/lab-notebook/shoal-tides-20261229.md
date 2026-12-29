# Can one shoreline model predict tides in the North and South Bay?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/shoal-tides-20261229.html) · Bay and coastal interfaces · 2026-12-29 · completed

The new drag calculation improved all five water gauges across three calendars. Local tide fits remained considerably more accurate.

## Question

Will local friction improve the tide without transferring a large error to another basin or masking an error at a single coastal gauge?

## Method

Start with Sturgeon's rotating survey calculation from the Bay prism study. Retain its 60 m bathymetric source, separate connected cells inside each 600 m patch, Coriolis term, indicative eastern radiation condition, western tide normalization, 56 astronomical components and Manning n=0.020. The existing control uses one fixed speed of 0.5 m/s in the quadratic resistance law. Repeat the 1.0 m/s and 0.25 m/s fixed-speed controls. Report no numerical adjustments to field times, amplitudes, Manning values or the eastern boundary.

Initialize every face at the 0.5 m/s control. First apply an energy-equivalent single-component resistance using only the modeled principal lunar semidiurnal (M2) face velocity, 8/(3π) times the peak normal speed. Second, include the transverse complex velocity formed from area-weighted orthogonal faces of adjacent patches, and use the magnitude of the two complex amplitudes in this speed formula. This is the approximation used in the Dutch work. Third, preserve the relative phase of both vector components and estimate the cycle-averaged dissipation of each normal component directly. Compare unidirectional, 90° out-of-phase circular and aligned cases analytically first.

For a higher-risk alternative derive one energy-equivalent rate from all eight principal tidal constituents together. At each shared face use the reconstructed physical vector and compute the ratio of mean speed times squared normal velocity to mean squared normal velocity. Evaluate over the prior 362-day training interval from the fitted San Francisco astronomical harmonics M2, N2, S2, K2, K1, O1, P1 and Q1. Sample at regular two-hour intervals and compare the interval shifted by one hour. Retain the final pressure solution for each of the 56 frequencies. This preserves cycle-mean dissipation on the trial history but cannot generate every shallow-water overtide.

Calculate all rates before reading any replays for this study. Iterate by fixed half relaxation and stop at 30 iterations with no production fallback. Verify convergence, physical power, the normalization at San Francisco and a nonnegative local damping rate. Every retained solution must balance storage, face divergence, momentum and work to the original relative tolerance of 10⁻⁷. Use a target relative mismatch below 0.001 on current-weighted effective speeds and below 0.5 percent on integrated energy dissipation, or classify unsupported. Record the reference and modeled speeds by depth band, map M2 amplitudes over the survey and report the tidal prism and currents. Repeat the primary multiconstituent trial on the 300 m grid to assess whether narrow passages are robust.

The tide at San Francisco provides forcing from a precomputed annual fit. Exclude both it and Point Reyes from every Bay level result. Use measured hours at Alameda, Richmond, Redwood City, Martinez and Port Chicago on the prior 09 UTC issue calendars, plus separate inland and stricter position checks. Reconstruct 336 hourly targets starting one hour after each launch. Take each model’s own mean stage error over the preceding 72 hours through an hour before launch as a separate offset, then repeat through five hours before launch. Require 85 percent valid history over 59 days, 20 of 25 recent hours and 58 of 72 hours in the offset. Require 90 percent common native measurements per forecast band and at least four launches. Repeat the earlier simultaneous-clock, all-finite and disjoint-date checks. Keep the 15-term, 56-term and unadjusted published tide, held reading and uniform San Francisco tide comparisons on the same support.

## Measured

Measure per-site bias, RMS, centered RMS, range and equal-site mean RMS on the full 336 h, hours 1–48, hours 49–168, week two and day 14. Retain every failure and state support by year. A useful physics gain requires at least one percent reduction against the previous rotating physical calculation in whole and week-two mean RMS in 2023, 2024 and 2021, no average increase over the first 48 hours or day 14, no site-band increase over five percent and no loss on delayed, disjoint or all-finite panels. A predictive gain requires those same checks against the independent per-site annual fits. Keep numerical, physical and forecasting conclusions separate. Report the matched published harmonic as an additional reference without claiming issued-model superiority.

The eight-constituent variant at 600 m is primary. Any parameter alternatives are mechanistic comparisons only. Confirm the sign of gains on the same clock at 300 m. Keep failed transport or numerical cases out of predictive use even if station error is low.

## Results

Fourteen-day mean gauge RMS fell from 18.66 to 15.68 cm in 2021, 16.99 to 14.03 cm in 2023 and 17.07 to 14.15 cm in 2024. The local tide fits scored 7.22, 7.35 and 7.23 cm respectively.

In 2024 the week-two result improved from 17.01 to 14.11 cm. Port Chicago’s full-period error fell from 28.96 to 22.80 cm. The finer survey retained the sign, and earlier cutoffs and separated launches passed.

The NOAA astronomical comparison scored 8.55, 14.67 and 8.23 cm on the three calendars. Its absent local offset and the historical nature of the replay preclude a claim about competing issued forecasts.

## Physics

The same bed, gate and measurement rules show how changing resistance changes tide propagation. Single-constituent alternatives failed the whole test.

## Prediction

A repeatable gain over a prior physical calculation still falls short of the per-site control. Previously studied periods limit independence.

## Decision

Keep the eight-constituent response for physical comparisons only. No public forecast replacement.

## Limitations

Historical replays can include post-issue observation corrections. Do not infer real-time issuance or public-model superiority. The acoustic meter sees a depth bin while the hydraulic model returns a patch-mean velocity. A match at one point does not validate section transport.

A physical model test cannot authorize an operational change. No deployment.

## Reproduction

Run quickcheck.py for the compact numerical audit, then use the linked replay guide for the complete computation. The input index distinguishes historical publications, station files and code identities.

## Record history

- 2026-12-29 · Registered hypotheses, calendar and acceptance rules before the calculation.
- 2026-12-29 · Keep the eight-constituent response for physical comparisons only. No public forecast replacement.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/shoal-tides-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/shoal-tides-20261229.json)
