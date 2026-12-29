# How narrowly can local rates bound an unseen peak?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/thermal-gaps-limits-20261229.html) · Missing temperature peaks · 2026-12-29 · completed

The largest earlier hourly change was the only bracket passing the 2022 peak screen. Even that bracket failed on some narrow cases.

## Question

Can one-sided hour-to-hour rates or a curvature constraint identify days whose measured maximum is reliable?

## Method

Fit the 2021 absolute adjacent and second-hour differences at each gauge. Compare maximum versus 99th-percentile limits for slope-only, curvature-only and both. Omit impossible intersections. Test full peak deletion, interior and edge deletion, and all 24 single omissions. Select the 2022 candidate accepting the most narrow tests at 99% or higher observed peak coverage across gauges in aggregate, with station failures shown. Also check widths and 2021 sample counts.

## Measured

A narrow case has estimated upper and lower daily maxima no more than 0.1°C apart. If no candidate meets 99% coverage on peak removals, retain the maximum slope as a diagnostic only. These empirical limits cannot be treated as a physical guarantee.

## Results

It covered 676 of 679 deliberately removed 2022 highs. Only four of six narrow cases were covered. The 2023 score was 634 of 638, including failures at Red Bluff.

The bracket covered 701 of 702 peak deletions in 2024 and 655 of 656 in 2026. Keswick and Balls Ferry each had one failure in different years.

## Physics

A rate limit can rule out a hidden maximum far from a warm pulse. The historical maximum rate need not persist.

## Prediction

High overall coverage provides little assurance about a rare, narrow near-peak gap.

## Decision

Use as a conditional sensitivity only. Keep the observed-data benchmark primary.

## Limitations

Observed-hour sensitivity on previous Sacramento and Feather summer archives. Use 2021 to set physical change scales, 2022 for selecting the gap method, 2023 for comparing forecast rules and 2024 then 2026 as separate checks. May through July only, no 2025. Dates appeared in prior research. All original missing data and forecast trajectories remain intact. A station reading and experienced fish temperature are distinct quantities.

The narrow-gap evidence assumes temperature changes resemble those sampled earlier. Forecast dates are shared with previous studies. Real temperature can peak between readings, and forecast starts overlap.

## Reproduction

Use python -B verify_final.py public for the visible evidence and follow reproduce.md for an exact replay with the earlier summer observations and archived forecasts.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/thermal-gaps-limits-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/thermal-gaps-limits-20261229.json)
