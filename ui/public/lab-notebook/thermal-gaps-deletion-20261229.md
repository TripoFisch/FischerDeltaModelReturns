# Can a missing hour be bridged without hiding a warm peak?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/thermal-gaps-deletion-20261229.html) · Missing temperature peaks · 2026-12-29 · completed

A quadratic through neighboring hours reduced peak-removal error but did worse on some other omissions.

## Question

Would an interpolator with local curvature, a daily harmonic fit or the same gauge's earlier average profile recover held-out highs?

## Method

On complete days remove each of 24 slots in turn, including each observed peak. Compare the retained maximum, nearest linear estimate, local quadratic fit using four closest observed hours, a two-harmonic day and the 2021 mean daily shape after level correction. Measure bias and absolute error at the peak, all hours and day edges. Freeze the 2022 lowest equal-site peak deletion mean absolute error, then test all later years without changing choices.

## Measured

Require lower peak-deletion and all-slot errors than retaining the maximum, no new large spurious high and improved results across sites before recommending interpolation. Never overwrite measured observations.

## Results

The equal-gauge absolute error for deleted daily peaks fell from 0.040°C to 0.025°C in 2024 and from 0.064°C to 0.049°C in 2026.

For all 2023 single deletions the quadratic increased errors larger than 0.3°C from six to seven. A prior daily shape produced 424 large errors that year.

## Physics

Temperatures often curve gently at an afternoon maximum. A sudden inflow can violate that local shape.

## Prediction

Measuring only deliberately hidden warm peaks favors an interpolator that can also invent a peak on other days.

## Decision

Reject unconditional substitution. Preserve both observed and missing readings.

## Limitations

Observed-hour sensitivity on previous Sacramento and Feather summer archives. Use 2021 to set physical change scales, 2022 for selecting the gap method, 2023 for comparing forecast rules and 2024 then 2026 as separate checks. May through July only, no 2025. Dates appeared in prior research. All original missing data and forecast trajectories remain intact. A station reading and experienced fish temperature are distinct quantities.

The narrow-gap evidence assumes temperature changes resemble those sampled earlier. Forecast dates are shared with previous studies. Real temperature can peak between readings, and forecast starts overlap.

## Reproduction

Use python -B verify_final.py public for the visible evidence and follow reproduce.md for an exact replay with the earlier summer observations and archived forecasts.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/thermal-gaps-deletion-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/thermal-gaps-deletion-20261229.json)
