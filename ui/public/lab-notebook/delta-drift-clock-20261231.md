# Do different sampling clocks hide a recent change in the salt error?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-drift-clock-20261231.html) · Forecast verification · 2026-12-31 · completed

Aligning earlier forecasts to the actual measurement clock recovered enough history at 788 of 790 station starts. This helped on two recent problem stretches but did not improve salt estimates consistently.

## Question

Can a gauge that reports between forecast hours tell us whether the new tidal correction is too large?

## Method

Use the sealed delta-drift-context forecasts, the matching model ledger, and only station history demonstrably available by the current issue. First reproduce the earlier history, forecast and exact-match counts for each supported station start. For prior Sturgeon forecasts from the last five days retain only targets within their first 25 hours after publication and within the last 72 hours at the current issue. Match the most recently published forecast that can bracket a real measurement. Both supports must be strictly later than that publication, no later than the current issue and no more than one hour apart. Use linear interpolation of the predicted values, never of the reading. Count true time matches and interpolations separately. Never use a measurement twice. Do not use forecast support that crosses a missing point.

Compare two existing limits, signed and tidal phase, using these reconstructed earlier errors. Keep the previous minimum support of 12 readings spanning 12 hours. For a third approach use only prior launches in the frozen cohort from the same software release, evaluating the proposed correction they would have given at each measured time. Fit a bounded fraction of the proposed change by absolute error, using the weighted median of observed correction divided by predicted correction, weighted by the absolute predicted correction. Require two distinct launches and the same 12 readings and 12 hours. Use the full prior estimate if there is no qualifying history. Apply these limits only through the first 25 hours from the nominal origin and return linearly to the earlier estimate by 50 hours. Verify late values are identical. No gauge-specific tuning.

Before joining any outcomes, freeze every trajectory and count matches. Use all earlier conductivity and salinity records. The reference is the lasting correction from the previous experiment. Keep its fallback to the issued forecast, its exact-time checks and all 350 published station and lead-day controls. Compare all supported and unsupported station starts together. Separate the first day, all leads, exact clock and day 14 in the full group. Keep the two later groups separate.

For conductivity, require lower median station RMSE and pooled absolute error than the earlier lasting estimate on the first day and both later groups, without an increase in either full-window statistic or exact-time median. Require no station more than 10 percent worse than the issued forecast on the first day, full comparison or either later group. Examine Antioch, False River and Grant Line Canal as known weaknesses. Require at least half of stations to beat DSM2 and the issued forecast in each panel. Report holding on its matched subset. For salinity apply the same checks separately. No operational change can be inferred from these reused dates.

## Measured

Earlier exact and interpolated residual counts, paired correction histories, station RMSE, pooled absolute error, win counts and local losses.

## Results

Reproduced the earlier correction and exact-match histories. The number of usable histories rose from 480 to 788 of 790. The latest four starts at Grant Line went from zero earlier exact matches to 264 aligned comparisons altogether.

On the latest one-day starts, limiting by tidal phase reduced conductivity RMSE at Antioch from 923.43 to 725.85 µS/cm, below DSM2 at 825.73. False River fell from 215.75 to 203.12 but DSM2 was closer at 192.34. Grant Line fell from 123.54 to 117.43, still worse than the issued 97.37.

The same phase limit increased first-day median error on the older full starts from 21.71 to 25.59 µS/cm and raised the full median from 33.79 to 34.94. Calibrating the size of the adjustment reduced the full median to 33.55 but raised first-day error to 24.36. Only 363 starts had enough same-release evidence for calibration.

Three synthetic checks passed. All 56,418 full-window pairs and day 14 results were reproduced. None of the three approaches passed either the conductivity or salinity gates.

## Physics

Errors can change sign within a tide. Separating the measurement clock from the hourly forecast clock restored evidence of these changes. A past error at the same lunar phase can still be a poor guide if the salt front shifts.

## Prediction

Better time support alone did not resolve the recent losses without introducing other errors. Grant Line needs a test of how much the tidal range and background concentration have changed.

## Decision

Keep the aligned history for further research. Reject all three adjustments as general replacements and preserve the earlier prospective test unchanged.

## Limitations

The historical cohort contains gaps. Only its prior launches with the same release inform the third rule. These are retrospective alternatives, not forecasts issued to the public.

Interpolation reconstructs forecast support at a measured time. It cannot recover unresolved fluctuations or confirm an instrument reading.

## Reproduction

Use the exact earlier forecast file and pre-issue ledger to run lock_clock.py, then the frozen verification store with score_clock.py as shown in README.md.

## Record history

- 2026-12-31 · Recorded the comparison, prior inputs and decision criteria before evaluating outcomes.
- 2026-12-31 · Keep the aligned history for further research. Reject all three adjustments as general replacements and preserve the earlier prospective test unchanged.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-drift-clock-20261231.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-drift-clock-20261231.json)
