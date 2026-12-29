# Where does a shared water budget predict actual current direction?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/prism-currents-20261229.html) · Bay and coastal interfaces · 2026-12-29 · completed

The shared water calculation did not match the earlier 35-day current estimate at any supported meter bin.

## Question

Can a conservative two-dimensional tide reproduce observed motion in the strait, on a shoal and through harbor approaches?

## Method

Use NOAA currents at s06010 bin 16 and s08010, s09010 and s10010 bins 4 and 2. Keep each bin separate and the original instrument minute in every UTC hour. Follow the prior 09 UTC launch calendar, every 72 hours from September 6 through October 17, 2023 and May 7 through December 15, 2024 inclusive. Use the original depth and deployment flags, rating nominal comparisons separately from matched vertical support. Mark all unavailable periods. No 2021 meter evaluation.

Solve the linear depth-integrated momentum and continuity equations as complex harmonics on a connected Bay grid. Each patch carries surface storage equal to its wet area. Each face carries one signed volume flux, positive from west to east or south to north. Impose a unit oscillating surface elevation on the western mouth. At the eastern cut use outgoing long-wave admittance, width times sqrt(gravity times local depth), for the main run. Compare a closed cut and a frequency-dependent continuation into a finite channel. Keep all other exterior edges closed. No river inflow or steady sea-level slope belongs in the harmonic calculation.

Solve all 56 frequencies with the 2022 gate amplitudes on the connected rotating 600 m grid. Compare raw depth-integrated velocity diagnostics with the paired observations and their published reference. Derive velocity from area-weighted transport over each axis's open faces and rotate UTM vectors to true east and north. Report the uncorrected comparison separately, including no rotation, reverse rotation, all parts aggregated to one per cell, 300 m aggregation, the two other east boundaries and two drag sensitivities. A depth-integrated velocity has different support from a point sensor.

Repeat the earlier 35-day single-meter control and mixed wave estimate, holding at least 60% of the history and 36 recent hours. For new projection trials use at least 58 observations in the preceding 72 hours, no later than one hour before launch, then repeat ending five hours early. Solve for east and north axes together with a constant intercept, rejecting rank loss or condition numbers above one million. Use model solutions as covariates, never observed levels after launch. Test each model at the instrument's native clock rather than interpolating a forecast to fit a target. Include a held-reading baseline and the unaltered published current harmonic where matched.

## Measured

At every supported bin compare vector RMSE and wrong direction when observed speed along the nominal flood bearing exceeds 10 cm/s. Require 70% common hourly data for each launch and horizon and at least four scored launches per bin. Report hours 1–48, days 3–7, week two, day 14 and the entire forecast. Compare additional subsets with the original published harmonic on exact clock and bin matches. Each latitude pair has a different local east and north. Never use a forecast at another location.

Require at least 1% improvement in whole and second-week vector RMSE over the earlier mixed predictor at every supported study bin, no first-48-hour or day-14 increase and no worse wrong-direction rate overall. Require continued advantage with five hours of latency and disjoint starts every fifth issue when four such starts exist. Flag the supported months and measurement types that fail these conditions. No point improvement can be interpreted as a better volume estimate.

## Results

The raw rotating 2024 calculation scored 36.28 cm/s at Martinez, 23.56 at Southampton Shoal, 19.66 at Oakland Outer Harbor and 26.92 at Oakland Inner Harbor in the principal bins. The corresponding earlier estimates scored 14.33, 11.80, 12.48 and 14.68 cm/s.

At Martinez, 13.04% of hours with an active along-channel measurement had the wrong direction in the raw solution, against 1.51% in the earlier estimate. There were 17,639 paired readings over 53 starts. The published harmonic did not have equivalent vertical support there.

The seven 2024 meter-bin records and three supported 2023 records all favored the earlier local estimate. The other four 2023 combinations lacked adequate common hours. Matched-depth published comparisons were available for five 2024 bins and no 2023 bins.

## Physics

The shared-face velocity is a depth-integrated calculation, whereas an acoustic bin samples a specific height and local setting. A wrong point direction does not by itself locate a water budget error.

## Prediction

All raw candidates failed the regional vector and direction tests. Large differences remain even when the forcing gauge and clocks are verified.

## Decision

Retain the mixed local meter reference and the physical discharge separately. Do not export a patch velocity as a calibrated local forecast.

## Limitations

The depth grid is a diagnostic approximation to a fixed shoreline aligned with local mean sea level. A modern compiled terrain can differ from the bed during any replay. Navigation structures, freshwater discharge, density, wind, waves, flood-dry migration and any subgrid conveyance below the sampling scale are unresolved unless separately registered.

The PORTS meter samples a specific depth and nearby flow, not a full cross section. A fitted mapping to each point cannot establish a direction or magnitude for all water in a grid cell.

Historical measurements can have been revised. First receipt is unverified. No deployment.

## Reproduction

Run quickcheck.py for the compact numerical audit, then use the linked replay guide for the complete computation. The input index distinguishes archived station files, terrain and historical publications.

## Record history

- 2026-12-29 · Registered hypotheses, calendar and acceptance rules before the calculation.
- 2026-12-29 · Retain the mixed local meter reference and the physical discharge separately. Do not export a patch velocity as a calibrated local forecast.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/prism-currents-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/prism-currents-20261229.json)
