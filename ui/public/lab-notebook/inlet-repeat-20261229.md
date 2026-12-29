# Will the combined shallow-water treatment survive a different tide?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/inlet-repeat-20261229.html) · Bay and coastal interfaces · 2026-12-29 · completed

All three gauges improved over a separate October tide. The simulated storm peak was still too sensitive to time step.

## Question

The first coupled treatment passed both development periods at 100 m and 200 m. Can this frozen candidate preserve the advantage on the complete October 2022 gauge record and under shorter Storm Pia time steps?

## Method

Freeze the crosslag treatment with the original geometry and the original deep-opening response time. Its four development panels passed. Do not inspect the other combination until this test is registered. Keep both alternatives visible, with no substitution or tuning. No change to the 20 m survey, storage curves, gate geometry or station mapping. The only new model setting is halving the Storm Pia step.

Replay the 1–17 October 2022 UTC archive from the earlier Scheldt transfer at 300 s on both grids for the original instantaneous geometry and crosslag. Keep the first two days for spin-up, all original 10-minute clocks, both qualifying masks and the originally archived native and exterior controls. Report earlier branched physics and effective aperture as context. Keep the April 2021 record unavailable because of its documented Marollegat gap. Do not request replacements or switch stations.

With only the exterior water level driving, compare on the preceding three-target station and hydraulic checks. Report signed momentum, local transfer and volume errors and retain all velocity extrema. On the same two grids repeat the coupled Storm Pia calculation at 150 s using unchanged continuous response times. No numerical retry with different tolerances or physical parameters. Retain an unsupported case explicitly.

## Measured

For a useful speed correction require no active-period face over 8 m/s or above nominal Froude one in either period at either spacing, and at least a 20 percent reduction of the largest 100 m speed in each period. Require no more than 20 percent difference in the peak speed between spacings in either period, computed relative to the coarser result. Report warm-up separately. The Froude diagnostic uses each model’s stated face depth, not a measured contemporaneous depth.

Against the corresponding 3 m cutoff solution require no more than one centimetre increase in equal-site RMS, no more than two centimetres increase at any gauge on either quality panel, and less than five percent change in mean tidal exchange, with identical closure starts and first closed time. Require all earlier station and hydraulic controls, positive mobile water, volume error below 0.1 percent of one tidal prism, leakage under 0.01 m³/s, nonnegative device dissipation to −1 W and independent momentum error under 10⁻⁷ m. Do not change treatment or stop rules after an unavailable, unstable or adverse run. An experimental pass supports examination only. There is no measured speed target.

For the October replay require a lower three-site mean RMS than the instantaneous geometry at both spacings and both quality masks and no increase at an individual gauge. Report the effect of omitting each day in turn. Compare first and second week errors. If seasonal support is incomplete, do not claim two-period transfer.

Require Storm Pia time-step refinement to preserve the closure episode count, first closure to one coarse step, mean prism within 5%, maximum face speed within 20% of each same-grid control and all site RMS changes within 2 cm. Check the original velocity, head, volume, power and leakage bounds. Failure at either promotes nothing.

## Results

With the observed exterior tide, equal-site RMS improved from 11.96 to 10.48 cm on the 100 m grid, and from 12.74 to 11.37 cm on the 200 m grid. Both weeks, all three sites and both quality screens improved. Removing any single day retained at least 1.35 cm gain on each grid.

The 100 m October internal maximum fell from 10.29 to 2.05 m/s and differed from the new 200 m peak by 0.60%. Earlier survey branches had a 15.25 cm stage error. Their historical effective entrance alternative did better at 6.95 cm.

In Storm Pia the shorter step increased the finer peak by 32.2%, with 43.8% disagreement between resolutions. Both exceed 20%. The April 2021 season remains unsupported because Marollegat lacked valid observations.

## Physics

The same 40 m storm opening near the barrier peaked differently at 150 and 300 seconds. Small changes in stage and mean exchange did not imply accurate short-term acceleration.

## Prediction

Both grids transferred the ordinary-tide gain. The full two-season check remains incomplete. A measured exterior driver prevents any issued-forecast claim.

## Decision

Retain the ordinary-gauge result as research. Withhold promotion because the storm peak failed the step test and no independent current meter confirms the simulated speeds.

## Limitations

The October test is separate from velocity development, though earlier research already used these measurements. No clean independent spring check is possible. The experiment uses future sea levels throughout, and gauge agreement cannot establish current velocity.

A physical model test cannot authorize an operational change. No deployment.

## Reproduction

Run quickcheck.py for the compact numerical audit, then use the linked replay guide for the complete computation. The input index distinguishes historical publications, station files and code identities.

## Record history

- 2026-12-29 · Registered hypotheses, calendar and acceptance rules before the calculation.
- 2026-12-29 · Retain the ordinary-gauge result as research. Withhold promotion because the storm peak failed the step test and no independent current meter confirms the simulated speeds.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/inlet-repeat-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/inlet-repeat-20261229.json)
