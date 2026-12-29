# Does the midpoint correction work with a different background?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/front-cadence-restore-20261229.html) · Bay and coastal interfaces · 2026-12-29 · completed

Tidal corrections transferred more consistently than the midpoint shift. The gain averaged 2.12 µS/cm and the typical paired change was tiny.

## Question

Without archived hydraulic replays, can we separate improvement from the tide calculation and improvement from the starting salinity?

## Method

Use a prelaunch background generated only from observations in days 14 through 7 before cutoff, with a level from the closing 25 hours of that older week. Apply a common five-day exponential adjustment using the later historical week. Test the original adjacent 25-hour difference, the average of 10th and 90th percentile differences and the median paired difference. Match the first model cycle to the final observed cycle with at least 75 valid readings. Use the same earlier range guard.

Apply half of the difference between the earlier week's fitted astronomical response and the known synthetic background's future response. Test the two original terms, the added compound terms and their combination with the midpoint offset. Contrast the one- and five-day time scales and holding the difference indefinitely. Include a separate bound with no older background at all, using the midpoint of recently observed residuals. Every predictor uses clocks and readings no later than the stated cutoff.

Require a usable older week and a usable closing week for the paired restoration test. Keep gauge-only comparisons on the widest supported cohort separately. Repeat earlier cutoff, scale, strict quality and time convention sensitivities.

## Measured

Require improvement over the same background and closing-level control in both periods and years. Explicitly identify a result caused by a weak background or an absent measurement.

Stop on a digest, station, clock, unit or support mismatch. Preserve adverse changes, missing records and excluded gauges. Freeze controls and candidate formulas before looking at outcomes. No choice of a production method from these tests. There is no 2017–18 QUAL or Sturgeon hydraulic run available here. Keep all comparisons separate from the earlier 2026 conditional replays.

## Results

At 271 eligible starts, adding the tide interactions to the previous adjustment reduced RMS over the first five days from 209.59 to 207.44 µS/cm and the fortnight from 288.30 to 286.19. It improved 184 fortnight estimates with zero losses beyond 5% against that control. Median paired improvement was only 0.018. The gain remained positive after omitting any station or launch.

Both years improved at both horizons. Outside the eight focal gauges, the fortnight result improved from 258.43 to 256.93. On 270 starts shared under every timing and sensor challenge, the recent correction scored 287.08 at the nominal launch and 299.36 using data a day older. The latter still beat the simpler correction at 301.45.

The uncorrected older week scored 307.49 and the mean offset alone 295.21 on the same fortnight cases. The midpoint plus new terms scored 287.83 with six losses over 5%. At five days it introduced 35 such losses. A median paired difference reached 285.74 but with three large losses. A 25-hour decay scored 291.39 and a permanent offset 315.94.

The interaction adjustment beat holding in 153 of 271 fortnight cases. At Port Chicago the first five days improved from 1,257.86 to 1,241.55. At fourteen days it scored 2,569.65, worse than the direct seven-day estimate at 2,324.72 and holding at 2,183.82. At Mallard Island the corrected fortnight score was 1,200.26 against 1,918.07 for holding.

## Physics

The older gauge tide is a synthetic background. A correction to this forecast does not transport or conserve salt. Here the identifiable effect is how the repeating signal and starting level interact.

## Prediction

The modest interaction benefit survives alternate clock and scale assumptions. The midpoint failed in 2017 over the full period and in 2018 at five days. No comparable historical hydraulic background was available.

## Decision

Carry the ordinary mean offset and tidal interactions into a longer-history station comparison. Hold the midpoint change and leave the solver unchanged.

## Limitations

The synthetic background is an older gauge tide. It is a controlled experiment on the correction alone. It cannot certify the earlier Sturgeon hydraulic adjustment or reproduce an issued forecast.

The base is 17a83e937d5fdd7b732e168197863c0315de07a4. Only the 2017 and 2018 CDEC spring and late summer conductivity archives are in scope. Use the April 1 and September 1 issue clocks and the same archive 14 days earlier, March 18 and August 18. The two target intervals meet without overlap. Use a fixed eight-hour shift from local labels to UTC and test one hour earlier as a convention check. Forecast quarter hours 1 through 1344. No other field windows, 2022 or 2023 sensors, protected data, outside requests or solver runs. All later weeks were used in other studies. The earlier weeks may have supplied history there. Treat the eight as calendar transfers for this method, not untouched observations.

## Reproduction

Run quickcheck.py for the compact numerical audit, then use the linked replay guide for the complete computation. The input index records public sources and quality constraints. The guide distinguishes the commands that use public evidence alone.

## Record history

- 2026-12-29 · Registered hypotheses, calendar and acceptance rules before the calculation.
- 2026-12-29 · Carry the ordinary mean offset and tidal interactions into a longer-history station comparison. Hold the midpoint change and leave the solver unchanged.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/front-cadence-restore-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/front-cadence-restore-20261229.json)
