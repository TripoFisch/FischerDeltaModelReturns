# Do individual bends improve tide propagation when their widths vary along the channel?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/strait-sequence-20261229.html) · Bay and coastal interfaces · 2026-12-29 · completed

Following each measured change of channel width gave little extra improvement over the same average strait profile.

## Question

Can we keep a narrow deep throat beside wider slower sections instead of averaging them into one geometry?

## Method

Use the seven surveyed widths in order in west and east Carquinez. Populate 15 sections at 14 equal intervals so that every odd-indexed section coincides with its actual transect. At internal even locations average the neighboring depth distributions. Retain the nearest measured profile at each endpoint. Preserve the original Manning coefficients and all other reaches.

Run the comparison with original strait lengths and again with all six mapped lengths. Use the 24-hour smooth prelude for the whole comparison. Compare each to its corresponding reach-averaged profile. An additional equal-resolution reference keeps the entire strait at a single profile. Test the western and eastern measured sections separately. Retain the extended earlier bank calculation outside the strait.

## Measured

Use the 12 seasonal forecasts and 10 December SFBOFS starts, public DWR hourly flows on the fixed UTC−8 interpretation, and native solver from the corridor experiment. Retain 96 hours of spinup, Point Reyes offset, 56-term astronomical San Francisco boundary, Port Chicago local MLLW conversion and the original masked support. Keep 900 s and 450 s steps. The rare additional DWR daylight alternative already tested separately does not qualify as a new year. Port Chicago acceptance compares on the same paired timestamps as the earlier solver. No new launches or weather terms.

Require 1% or more improvement in 14-day RMSE and centered shape in each year against the specified parent, no week-two or final-day regression over 5%, positive gain with each launch deleted, no reversal when halving step, and conservation and depth checks in the original solver plan. Keep M2 magnitude and lag, absolute error and bias as independent diagnostics. No promotion before winning against the station fit and checking more seasons. Retain all cases with missing data or numerical failures.

## Results

With mapped lengths, replacing repeated average sections by individual measured sections changed 14-day RMSE from 10.97 to 10.97 cm in 2023 and from 12.86 to 12.83 cm in 2024.

The original travel lengths and the separate west-only and east-only variants also missed the 1% improvement threshold.

## Physics

The comparison kept the same fine grid and represented width changes along the channel. Lateral momentum exchange at bends remains unresolved.

## Prediction

The small changes did not justify a more complicated sequence of sections for this depth-averaged route.

## Decision

Retain the measured reach averages as the simpler research control.

## Limitations

The original chronology, hydrograph and survey remain fixed. A converged calculation cannot prove a bank is permanently wet. Survey widths can include side pools unavailable to along-channel flow.

Historical measurements can have been revised. First receipt is unverified. No deployment.

## Reproduction

Use the supplementary replay guide with the original station, terrain and forecast receipts. Check paired support and timing in the registered plan before reading the reported comparisons.

## Record history

- 2026-12-29 · Registered hypotheses, calendar and acceptance rules before the calculation.
- 2026-12-29 · Retain the measured reach averages as the simpler research control.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/strait-sequence-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/strait-sequence-20261229.json)
