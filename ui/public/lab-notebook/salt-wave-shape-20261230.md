# Can a station's recent salt pulses improve both weeks of a forecast?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/salt-wave-shape-20261230.html) · Whole-system quality assessment · 2026-12-30 · completed

Transferring the recent shape of salt pulses lowered 2026 error slightly but increased 2022–23 error. Neither alternative improved both calendars.

## Question

Does transporting the measured shape of a salt pulse into an otherwise fixed tidal forecast help more than a smoothed tide, timing and echo, or holding the last reading?

## Method

Use only the exact 43 sites, 13 already examined starts and their earlier seven-day cut from bay_tide_window_20261229. Preserve and verify the prior input, station and prediction hashes. Start with the frozen equal average of lag and guarded echo (mean in the earlier joined table), without reading the scores or observations during generation. Use only the corresponding training interval through each launch. Freeze and hash new predictions before scoring in a different process. Do not open other periods, the separate December verification, protected outcomes or private operating stores.

Primary test transfers the skew of the preceding fortnight's high-frequency excursions to the predicted excursions by a monotone empirical quantile map. Remove each wave's mean and standardize its amplitude, then reapply the predicted mean and spread. Blend halfway with the original wave. Retain baseline if support below 80% or variance negligible. First independent alternative uses only the difference between recent and predicted daily background at launch, smoothly relaxing in one 25-hour tide. Second alternative decomposes the lag and echo residuals into high and low frequencies and uses the guarded echo wave on the lag estimate's own slowly changing level. Keep nonnegative and use no target-dependent switches.

Repeat the earlier archive comparison down to counts and error against hold, smooth, lag and mean. Score every day, first five days, second week, last day and full available interval. Keep the prior minimum 24 observations and add an 80% coverage sensitivity. Show mean of station-start RMSE and MAE, sign and rank of losses and wins against the equal average, and days of missing data. A candidate must improve the mean primary error and MAE at full horizon for the two later calendar groups, hold its own at the seven-day earlier cut, avoid greater than 5% individual full-window losses and leave results supported on 80% coverage. Treat these tests as retrospective station diagnostics without claims about the solver or competitor.

## Measured

Timing controls, counts, conductivity in µS/cm, average station RMSE, MAE, relative changes per station, both cutoffs and lead days.

## Results

Across 213 well-covered station starts in 2026, mean station RMSE changed from 398.185 to 397.999 µS/cm. The same rank transfer took 107 earlier comparisons from 283.476 to 284.606. Holding scored 576.916 and 394.683 respectively.

Replacing only the rapid signal with the echo reached 397.769 in 2026 but 287.402 on the earlier calendar, including six losses over 5%. Relaxing a daily offset improved the earlier tests to 283.250 but raised the recent result to 398.257.

On the earlier launch clock rank transfer worsened both later seven-day groups. Sparse coverage did not explain away the reversal.

## Physics

Tidal pulses can be asymmetric, but their recent distribution is not always transferable when the background salt front changes.

## Prediction

These historical station tests control observation time. They cannot prove real-time receipt, operational skill or a solver improvement.

## Decision

Reject all three changes. Test a much shorter correction at launch separately.

## Limitations

Earlier observations are archived by timestamp. They cannot demonstrate receipt at the time of launch. Starts are reused and instruments are not independent.

## Reproduction

Use the verified inputs and separate forecast and scoring commands in tools/validation/salt_wave_shape_20261230/README.md.

## Record history

- 2026-12-30 · Recorded controls, acceptance criteria and exclusions before inspecting the new test results.
- 2026-12-30 · Repeated the predictions and scores in separate processes, matched 3,354 earlier comparison rows and passed nine unit tests.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/salt-wave-shape-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/salt-wave-shape-20261230.json)
