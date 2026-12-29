# Does more realistic damping improve channel currents as well as tide height?

Does a smaller water-level error mean better current speed and direction at the same acoustic instruments?

## Design

Start with Sturgeon's rotating survey calculation from the Bay prism study. Retain its 60 m bathymetric source, separate connected cells inside each 600 m patch, Coriolis term, indicative eastern radiation condition, western tide normalization, 56 astronomical components and Manning n=0.020. The existing control uses one fixed speed of 0.5 m/s in the quadratic resistance law. Repeat the 1.0 m/s and 0.25 m/s fixed-speed controls. Report no numerical adjustments to field times, amplitudes, Manning values or the eastern boundary.

Initialize every face at the 0.5 m/s control. First apply an energy-equivalent single-component resistance using only the modeled principal lunar semidiurnal (M2) face velocity, 8/(3π) times the peak normal speed. Second, include the transverse complex velocity formed from area-weighted orthogonal faces of adjacent patches, and use the magnitude of the two complex amplitudes in this speed formula. This is the approximation used in the Dutch work. Third, preserve the relative phase of both vector components and estimate the cycle-averaged dissipation of each normal component directly. Compare unidirectional, 90° out-of-phase circular and aligned cases analytically first.

For a higher-risk alternative derive one energy-equivalent rate from all eight principal tidal constituents together. At each shared face use the reconstructed physical vector and compute the ratio of mean speed times squared normal velocity to mean squared normal velocity. Evaluate over the prior 362-day training interval from the fitted San Francisco astronomical harmonics M2, N2, S2, K2, K1, O1, P1 and Q1. Sample at regular two-hour intervals and compare the interval shifted by one hour. Retain the final pressure solution for each of the 56 frequencies. This preserves cycle-mean dissipation on the trial history but cannot generate every shallow-water overtide.

Use only direct velocity from the shared water calculation, projected from the matched patch into true east and north. Repeat all usable cases on the existing NOAA s06010 bin 16, s08010, s09010 and s10010 bins 4 and 2. Match the original minute in every UTC hour. Apply the same exact 09 UTC start grid every three days in 2023 and 2024, deployment and depth flags and the published current predictions only on the same bins and clocks. Compare the direct physical velocities, held reading, 35-day and mixed meter predictors. Recompute prior controls only if the archive cannot supply their exact values. No 2021 meter comparison.

Require 70 percent matched hours per forecast band and at least four forecasts per bin. Preserve each bin and vertical-support check. Repeat with a five-hour input delay for the historical meter controls and every fifth issue if support permits. Check vector RMS and wrong direction when the observed speed along the flood bearing exceeds 10 cm/s. Record every supported bin and all five lead bands used for the tidal heights.

## Evidence and decision

For the eight-constituent primary require whole and week-two vector RMS at least one percent lower at every supported bin, no increase in first-48-hour or day-14 error, no overall increase in wrong-direction rate, numerical admissibility and no reversal on delayed or separated checks. Apply independently against the previous rotating solution and the mixed point predictor. Never substitute a neighboring bin or a section discharge for an acoustic reading. No local regression can change the conserved model.

## Calendar and protection

Offline research alongside Sturgeon 2.1.3. Reuse the publicly identified terrain and the NOAA CO-OPS records from the earlier Bay strait and coastal shelf experiments. For river diagnostics only, allow California DWR Dayflow water-year files 2021 through 2024 filtered to calendar dates in 2021, 2023 and 2024. Exclude any water-year 2025 file, even when the UTC forecast starts in 2024. The already staged 2024 Freeport USGS discharge from 1 January through 16 September is a separate diagnostic. Do not request other measurements. Use the original annual windows and eligibility rules. The 2022 fit through December 28 drives the 2023 development and 2024 transfer replays. A separate 2020 fit through December 27 drives the earlier 2021 check. The clock cutoffs and region exclusions of those studies still apply. Do not use 2025 or protected C97, Delta or other holdout data. No deployment.

The timestamps constrain access in each reconstruction. Historical data may include corrections and do not establish actual first receipt. This is a new method on previously examined years. Those years are not new blind observations. Report every eligible gauge, current meter and failure. Distinguish depth-integrated flux from point readings and numerical conservation from agreement with the world. Do not calibrate against any evaluation window.

## Limits

Historical replays can include post-issue observation corrections. Do not infer real-time issuance or public-model superiority. The acoustic meter sees a depth bin while the hydraulic model returns a patch-mean velocity. A match at one point does not validate section transport.
