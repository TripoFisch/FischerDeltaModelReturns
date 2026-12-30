# How long should a station tide remember a timing change?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/salt-lunar-duration-20261230.html) · Whole-system quality assessment · 2026-12-30 · completed

Shortening the lifetime of a timing change helped when the original station forecasts launched. Moving the launch back a week still reversed the improvement in the recent sample.

## Question

Does a short clock correction help at a gauge without assuming the same mismatch throughout the forecast?

## Method

Use the same frozen station data, six lunar cycles strictly before issue and 26 calendar clocks. Keep the station mean, direct shift and half-strength controls. Use no hydraulic series. Compare four prespecified alternatives for the wave and rate midpoint before clipping. First, replace the 120-hour decay with one double M2 period. Second, apply only half strength with that shorter memory. Third, use a continuously varying correction from the earlier three cycles. Project their centered residuals on the candidate opening change and use the median clipped fraction, with the same 62-slot coverage and the original five-day decay. Fourth, estimate the shift in both half-weeks. Require the signed wave and limb directions to agree across both intervals with no contradictory directions. Apply the smaller change common to both half-week proposals at each quarter and keep the original decay.

Evaluate the two later calendar groups, the 2017 and 2018 group, each preceding week and matched QUAL and holding rows on identical support. Check both errors, the first and last day and large station losses. Require lower RMSE and MAE on the five-day and complete horizons in the two later groups, no reversals on shifted-week dense comparisons, no lost matched wins or large station losses on main comparisons. No station-specific parameters.

## Measured

Errors, large losses, matched margins, agreement of transfer date results.

## Results

Relaxing over one lunar day lowered mean station RMSE in the 2022 and 2023 group from 161.71 to 160.98 µS/cm over five days and 283.48 to 283.28 across the complete windows. In 2017 and 2018 the full-period change was less than 0.01.

On the six recent starts the short correction lowered 340.49 to 339.28 over five days and 398.18 to 397.87 overall. First-day error fell from 281.74 to 279.73 while the day 14 difference was below 0.001. Neither short correction produced a large station loss on the two principal windows.

On the earlier-week replay the recent average rose from 325.90 to 326.33 at full strength and 326.04 at half strength. Both lost a win over holding. The earlier-cycle projection and overlap proposals increased the same error to 328.48 and 328.50, with two losses above 5% each. The same comparison improved in the other two date groups at short memory.

The short correction beat QUAL at 15 of 21 five-day and 14 of 21 full comparisons. On the 15 stricter positions it won nine over both weeks but missed by 671.45 on average versus 616.17 for QUAL. No competitor result from a later date was used to select a shift.

## Physics

Consecutive waves can have different timing even with a similar daily cycle. A rapid decay limits the influence of one estimated delay. An apparently consistent earlier cycle still cannot guarantee the next wave.

## Prediction

The gain did not survive changing the recent launch clock. These are prior-station-only reconstructions and have no hydraulic coverage on the earlier dates.

## Decision

Reject all four changes as general defaults. Keep the station forecast unchanged. Next investigate whether the gain on the hydraulic fields reflects true propagation by comparing nearby gauges along connected reaches.

## Limitations

The same station histories recur. This is an offline comparison of timing rules. No new seasons, issued products or new hydraulic comparisons.

## Reproduction

Reproduce both runs with the guide. All 49 combined tests passed. The two forecasts, earlier controls and complete score files agreed for all 26 starts.

## Record history

- 2026-12-30 · Recorded controls, acceptance criteria and exclusions before inspecting the new test results.
- 2026-12-30 · Verified every direct and half-strength array against the previous timing study before opening the scores.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/salt-lunar-duration-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/salt-lunar-duration-20261230.json)
