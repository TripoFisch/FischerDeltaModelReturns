# Do small passages and island edges change tidal current direction?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/rims-velocity-20261229.html) · Bay and coastal interfaces · 2026-12-29 · completed

The better shoreline did not resolve Bay-wide errors at the acoustic meters.

## Question

Can resolving the true mesh edge improve currents measured at four Bay stations without using local meter coefficients?

## Method

Compare the earlier 8,429-vertex model against the connected full survey, cavity and sleeve grids with ordinary nodal depth, and both simplified grids with conservative wet-volume integration. Retain the same western ocean tide, rotation, eastward wave radiation, uniform Manning coefficient and 0.5 m/s drag speed. Require all ten placements, all normalized numerical budget residuals below 10⁻⁷ and the previously registered geometric checks. Verify the legacy pressure response against its archived complex station values before scoring any new geometry. Keep every machine result with the winning rows.

Reuse Sturgeon’s earlier 14-day historical tide and current replays, with the 2022 San Francisco tide coefficients driving 2023 and 2024 and the earlier 2020 coefficients driving 2021. Use the identical 56 frequencies, 336 target hours, eligibility rules, 1 h and 5 h gaps, and the same prior-only measured corrections. No observed future tide, velocity, river flow or pressure is a driver. Compare all fixed alternatives without selecting again between years. These are familiar calendar years, with archives compiled after the fact. A separate year tests transfer within this study. It cannot certify unseen or operational performance.

Project each physical field into east and north using the inherited true-bearing check, then use the exact archived meter timestamps and retained near-surface and lower bins. Check every eligible 2023 and 2024 period against the previous native field, both older gridded controls, local mixed predictor, held velocity and the NOAA current prediction where supported. Also report the no-history view separately.

## Measured

For each supported meter and year require at least 1% lower vector RMS error in both whole-period and second-week tests, no additional wrong flood directions above 0.1 m/s absolute measured along-channel speed, no short or final-day regression and lower error on each supported earlier-input and spaced check. Keep all unsupported records visible. A better point prediction cannot authorize a change to the volume transport.

The current comparison against the previous pressure solver and local mixed predictor is per record. A domain-wide change requires every eligible record to pass both. Drop no meter because another depth or site is more favorable.

## Results

The full survey passed the current screen against the earlier geometry on four of ten supported records. With the shore ring and integrated depth, fixed drag passed none. Four other records in 2023 lacked sufficient support.

In 2024 at Martinez the earlier current RMS was 34.32 cm/s, versus 39.52 cm/s for the full and 39.54 cm/s for the volume-preserving ring. The comparable published harmonic prediction had 14.63 cm/s.

## Physics

Point velocities remain sensitive to flow direction, vertical sampling and within-channel geometry, even if total water height changes little.

## Prediction

No newly benchmarked physical solution passed on every record against the local mixed estimates.

## Decision

Reject replacement of the meter predictors. Keep the unsupported and wrong-direction comparisons in every follow-up.

## Limitations

A depth-averaged velocity and a point acoustic reading can differ even with a correct section flux. Meter coverage in 2023 was partial in the prior audit.

A physical model test cannot authorize an operational change. No deployment.

## Reproduction

Run quickcheck.py for the compact numerical audit, then use the linked replay guide for the complete computation. The input index distinguishes historical publications, station files and code identities.

## Record history

- 2026-12-29 · Registered hypotheses, calendar and acceptance rules before the calculation.
- 2026-12-29 · The first scoring launch stopped before comparisons on a resource path assertion. Registered the archive-first launcher and preserved all frozen methods and dates.
- 2026-12-29 · Reject replacement of the meter predictors. Keep the unsupported and wrong-direction comparisons in every follow-up.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/rims-velocity-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/rims-velocity-20261229.json)
