# Can the tide improvement travel to the existing two-hour archive?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/strait-cadence-20261229.html) · Bay and coastal interfaces · 2026-12-29 · completed

The tide improvement survives fitting and initializing on alternate hours.

## Question

If the astronomical basis helps, can we obtain the same gain on the Bay engine’s coarser record?

## Method

The normal Bay extension trains every two hours. Repeat all fits on even UTC hours and then on odd UTC hours, limiting period to 5 hours or longer. Use the same frozen 2022 annual training calendar. Preserve hourly recent data in the first portability panel. In a stricter second panel, also estimate the offset from the most recent three days of those alternating hours. Keep all targets hourly in both panels.

Use the annual 15-term and automatic astronomical sets with and without the two longer terms. Include a simple unmodulated variant with the same larger constituent list as a no-UTide control. Fit that comparison by direct sine and cosine at fixed central astronomical speeds, without any local correction. Report any error due to frequency selection versus the correction itself.

## Measured

Use UTC origin 09, one launch every 72 h from 2 April to 17 October 2023 for development, then the identically scheduled transfer from 2 April to 15 December 2024. Also include every November 1–December 15 launch at 09 UTC in a separate matched-cycle panel on transfer. Targets are hours 1 to 336. Require at least 20 of the last 25, 58 of the last 72, and 85% of 59 days of valid historical readings. No observation more recent than one hour before issue. Ignore flagged observations in the main results. Record sensitivity to finite flagged targets and to a five-hour input delay. No information from the published tide enters our calculation.

Control is the repository Bay extension’s tidal fit at each gauge on the 2022 calendar, omitting flow and wind in every arm, plus the stage residual averaged over the preceding 72 hours. This isolates extension physics. It is not a rerun of the production SFBOFS field or a calibrated forecast of runoff. Also show the unadjusted harmonic fit, holding the last reading, and published CO-OPS predictions on the same clock, location and local MLLW datum. All candidates use the same fixed observation mask and previous cutoffs. No assumed cross-station equality of MLLW.

Score paired RMSE in metres, MAE, signed bias, per-day results and errors over hours 1–48, 49–168, 169–336 and 313–336. Use equal stations. Record adverse site changes, sparse support, within-launch de-meaned tide RMSE and signed range error separately. Require 90% of times per station per band. A candidate may be recommended only after an improvement in both years by at least 1% in whole and second-week station-mean RMSE, no worse first 48 hours or last day, no station worse than 5% in any band, positive overall change on 15-day spaced launches, plus no loss of overall gain under delayed inputs and on all finite target readings. Report dependence on any one station, observed variability across launches and any loss to the published tide. No replacement or live release. Decline a competitor win unless the matched error is smaller, and distinguish a relative RMS reduction from absolute error. Overlap and shared sensors limit significance.

For a portable result beat the matching 15-term fit by the 1% thresholds on each half of the time grid, in both years. Also report centered tide-shape sensitivity and the comparison against the original hourly gauge fit. A gauge proxy cannot validate an untested cell forecast.

## Results

Even-hour and odd-hour fits with 46 lines give 7.30 and 7.29 cm over 14 days in 2023 when earlier readings also arrive every two hours. The equivalent 15-term fit gives 8.70 cm.

In 2024 those figures are 7.11 and 7.09 cm against 9.68 cm. Both time grids clear the checks against the corresponding 15-term control.

## Physics

The two-hour grid requires excluding short periods to avoid aliasing. All scores still use the original hourly targets.

## Prediction

This supports the cadence of the historical field archive. Gauge series have different spatial support from mesh cells.

## Decision

Test the 46-line option on native fields with unchanged weather and outflow terms.

## Limitations

A gauge lacks the spatial interpolation, forecast wind and river terms of the operational mesh. A gain here justifies a frozen field test.

Historical measurements can have been revised. First receipt is unverified. No deployment.

## Reproduction

Rebuild the station inputs and paired reports using the linked reproduction guide. The input receipt identifies every source response. Review the registered comparison rules before interpreting results.

## Record history

- 2026-12-29 · Registered hypotheses, calendar and acceptance rules before the calculation.
- 2026-12-29 · Test the 46-line option on native fields with unchanged weather and outflow terms.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/strait-cadence-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/strait-cadence-20261229.json)
