# Does preserving the last measured salt level help at launch?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/salt-launch-memory-20261230.html) · Whole-system quality assessment · 2026-12-30 · completed

Anchoring the first forecast to a recent reading lowered average first-day conductivity error in both later calendars but left sizable individual losses.

## Question

Does a tidal-cycle transition from the last measurement improve local station predictions at short leads without compromising two-week performance?

## Method

Use only the same historic 43 gauges and 13 permitted pairs of clocks as salt-wave-shape-20261230. Repeat the full forecast isolation, hash checks and independent scoring process. Preserve the previous equal average as control. No new post-launch values for prediction.

First test the launch mismatch. Estimate forecast conductivity at issue by one-step backward linear extrapolation. If the last archived reading is within 15 minutes of issue, extrapolate the model to its exact age and fade the mismatch exponentially over one half of a 12.4206 hour tide. Second use a linear combination of forecast increments and holding that same measurement, fading the hold fraction from one to zero over one quarter of a tide. Third use the difference of trimmed 25-hour means ending at issue and beginning just after issue. Trim ten percent at each end and relax the difference in one 12.4206 hour tide. Require 80% recent coverage for the trimmed mean. Only the third option can activate after greater delay. Enforce nonnegative conductivity.

Repeat equal station-start RMSE, MAE and counts by calendar, 80% sensitivity, both weeks, five days, day 14, daily and one-week-earlier cuts. Primary objective is day one. Require both MAE and RMSE gains in both later groups on day one, no full-interval group loss or over 5% individual loss, and no reversal of the benefit on earlier-cut tests. Preserve all failed results and confirm exact stored control reproduction.

## Measured

Conductivity MAE and RMSE, direction and magnitude of losses, start and site coverage at each lead.

## Results

In 2022–23, mean first-day RMSE fell from 130.148 to 124.622 µS/cm on 111 well-covered starts. In 2026 it fell from 281.745 to 279.508 across 210. Mean absolute errors fell from 104.141 to 98.176 and 231.576 to 226.162. Both earlier launch checks also improved.

On day one, 16 earlier and 26 recent comparisons worsened more than 5%. Two-week group errors fell from 283.476 to 283.222 and 398.185 to 398.180. None of the two-week individual errors rose over 5%. The final day was unchanged at the reported precision.

Fading the held reading and relaxing a trimmed mean increased recent first-day RMSE to 283.048 and 282.725. The oldest group's first-day absolute error increased 0.41 with the offset.

## Physics

The latest measurement can anchor a tidal prediction without replacing the future wave. A brief adjustment cannot correct persistent salt supply errors.

## Prediction

These historical station tests control observation time. They cannot prove real-time receipt, operational skill or a solver improvement.

## Decision

Keep the offset as a research lead only. Check delayed or suspect readings and large individual losses before considering real forecasts.

## Limitations

An issue measurement may not arrive in time. No transfer to live station forecasts or the hydraulic solver from a hindsight clock.

## Reproduction

Use the verified inputs and separate forecast and scoring commands in tools/validation/salt_wave_shape_20261230/README.md.

## Record history

- 2026-12-30 · Recorded controls, acceptance criteria and exclusions before inspecting the new test results.
- 2026-12-30 · Repeated the predictions and scores in separate processes, matched 3,354 earlier comparison rows and passed nine unit tests.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/salt-launch-memory-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/salt-launch-memory-20261230.json)
