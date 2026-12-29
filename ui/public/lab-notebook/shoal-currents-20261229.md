# Does more realistic damping improve channel currents as well as tide height?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/shoal-currents-20261229.html) · Bay and coastal interfaces · 2026-12-29 · completed

Only four of ten eligible year and bin comparisons passed against the prior physics. All four are at Oakland Inner Harbor.

## Question

Does a smaller water-level error mean better current speed and direction at the same acoustic instruments?

## Method

Start with Sturgeon's rotating survey calculation from the Bay prism study. Retain its 60 m bathymetric source, separate connected cells inside each 600 m patch, Coriolis term, indicative eastern radiation condition, western tide normalization, 56 astronomical components and Manning n=0.020. The existing control uses one fixed speed of 0.5 m/s in the quadratic resistance law. Repeat the 1.0 m/s and 0.25 m/s fixed-speed controls. Report no numerical adjustments to field times, amplitudes, Manning values or the eastern boundary.

Initialize every face at the 0.5 m/s control. First apply an energy-equivalent single-component resistance using only the modeled principal lunar semidiurnal (M2) face velocity, 8/(3π) times the peak normal speed. Second, include the transverse complex velocity formed from area-weighted orthogonal faces of adjacent patches, and use the magnitude of the two complex amplitudes in this speed formula. This is the approximation used in the Dutch work. Third, preserve the relative phase of both vector components and estimate the cycle-averaged dissipation of each normal component directly. Compare unidirectional, 90° out-of-phase circular and aligned cases analytically first.

For a higher-risk alternative derive one energy-equivalent rate from all eight principal tidal constituents together. At each shared face use the reconstructed physical vector and compute the ratio of mean speed times squared normal velocity to mean squared normal velocity. Evaluate over the prior 362-day training interval from the fitted San Francisco astronomical harmonics M2, N2, S2, K2, K1, O1, P1 and Q1. Sample at regular two-hour intervals and compare the interval shifted by one hour. Retain the final pressure solution for each of the 56 frequencies. This preserves cycle-mean dissipation on the trial history but cannot generate every shallow-water overtide.

Use only direct velocity from the shared water calculation, projected from the matched patch into true east and north. Repeat all usable cases on the existing NOAA s06010 bin 16, s08010, s09010 and s10010 bins 4 and 2. Match the original minute in every UTC hour. Apply the same exact 09 UTC start grid every three days in 2023 and 2024, deployment and depth flags and the published current predictions only on the same bins and clocks. Compare the direct physical velocities, held reading, 35-day and mixed meter predictors. Recompute prior controls only if the archive cannot supply their exact values. No 2021 meter comparison.

Require 70 percent matched hours per forecast band and at least four forecasts per bin. Preserve each bin and vertical-support check. Repeat with a five-hour input delay for the historical meter controls and every fifth issue if support permits. Check vector RMS and wrong direction when the observed speed along the flood bearing exceeds 10 cm/s. Record every supported bin and all five lead bands used for the tidal heights.

## Measured

For the eight-constituent primary require whole and week-two vector RMS at least one percent lower at every supported bin, no increase in first-48-hour or day-14 error, no overall increase in wrong-direction rate, numerical admissibility and no reversal on delayed or separated checks. Apply independently against the previous rotating solution and the mixed point predictor. Never substitute a neighboring bin or a section discharge for an acoustic reading. No local regression can change the conserved model.

## Results

In 2024 the principal inner harbor bin improved from 26.92 to 25.81 cm/s vector RMS and wrong directions fell from 1,159 to 657 of 21,692 active matches.

Southampton’s error fell from 23.57 to 20.03 cm/s in bin 4, but wrong directions rose from 786 to 935 of 21,788. Four 2023 bins lacked historical support. No supported bin passed against the mixed local predictor.

## Physics

A pressure field that gives better levels can still predict the wrong velocity at a depth-specific instrument. Bed friction alone cannot resolve that difference.

## Prediction

No complete meter pass. Comparing depth averages with point velocities is a limited test.

## Decision

Reject this method as a direct current forecast. Keep its level evidence separate and retain all unsupported panels.

## Limitations

Historical replays can include post-issue observation corrections. Do not infer real-time issuance or public-model superiority. The acoustic meter sees a depth bin while the hydraulic model returns a patch-mean velocity. A match at one point does not validate section transport.

A physical model test cannot authorize an operational change. No deployment.

## Reproduction

Run quickcheck.py for the compact numerical audit, then use the linked replay guide for the complete computation. The input index distinguishes historical publications, station files and code identities.

## Record history

- 2026-12-29 · Registered hypotheses, calendar and acceptance rules before the calculation.
- 2026-12-29 · Reject this method as a direct current forecast. Keep its level evidence separate and retain all unsupported panels.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/shoal-currents-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/shoal-currents-20261229.json)
