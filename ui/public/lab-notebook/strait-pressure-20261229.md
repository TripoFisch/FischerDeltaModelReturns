# Where should the slow water-level offset go?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/strait-pressure-20261229.html) · Bay and coastal interfaces · 2026-12-29 · completed

A recent water-level offset helps the first tides. Replacing the three-day offset makes week two worse.

## Question

Can an offshore signal help retain sea-level anomalies without making a weather pulse last two weeks?

## Method

Use the unchanged 2022 astronomical tide plus three alternatives to the local 72-hour offset. The first persists the last 25-hour residual, about one lunar day. The second combines a 29.5-day residual background with the difference between that background and the latest 25-hour residual relaxing exponentially over 36 hours. These are fixed scales, not a search.

The third uses the interstation median of the latest 25-hour residual minus its 29.5-day background at Point Reyes, San Francisco and Richmond to represent the common weather anomaly. Carry the median for 36 hours of exponential decay and the local departure for 12 hours. Keep the site’s own monthly background. Every site uses its own harmonic datum. Divide pressure here by its effect on water level only in the interpretation. No atmospheric pressure records are used.

## Measured

Use UTC origin 09, one launch every 72 h from 2 April to 17 October 2023 for development, then the identically scheduled transfer from 2 April to 15 December 2024. Also include every November 1–December 15 launch at 09 UTC in a separate matched-cycle panel on transfer. Targets are hours 1 to 336. Require at least 20 of the last 25, 58 of the last 72, and 85% of 59 days of valid historical readings. No observation more recent than one hour before issue. Ignore flagged observations in the main results. Record sensitivity to finite flagged targets and to a five-hour input delay. No information from the published tide enters our calculation.

Control is the repository Bay extension’s tidal fit at each gauge on the 2022 calendar, omitting flow and wind in every arm, plus the stage residual averaged over the preceding 72 hours. This isolates extension physics. It is not a rerun of the production SFBOFS field or a calibrated forecast of runoff. Also show the unadjusted harmonic fit, holding the last reading, and published CO-OPS predictions on the same clock, location and local MLLW datum. All candidates use the same fixed observation mask and previous cutoffs. No assumed cross-station equality of MLLW.

Score paired RMSE in metres, MAE, signed bias, per-day results and errors over hours 1–48, 49–168, 169–336 and 313–336. Use equal stations. Record adverse site changes, sparse support, within-launch de-meaned tide RMSE and signed range error separately. Require 90% of times per station per band. A candidate may be recommended only after an improvement in both years by at least 1% in whole and second-week station-mean RMSE, no worse first 48 hours or last day, no station worse than 5% in any band, positive overall change on 15-day spaced launches, plus no loss of overall gain under delayed inputs and on all finite target readings. Report dependence on any one station, observed variability across launches and any loss to the published tide. No replacement or live release. Decline a competitor win unless the matched error is smaller, and distinguish a relative RMS reduction from absolute error. Overlap and shared sensors limit significance.

## Results

For the simple tide calculation the 25-hour offset lowers the first 48 hours from 7.71 to 7.37 cm in 2023. The full run rises from 8.70 to 8.79 cm. The 2024 full run rises from 9.68 to 10.11 cm.

Both local and coast-wide relaxation toward the monthly background give 8.94 and 10.14 cm over the two years.

## Physics

The measured offset mixes weather, river level, datum and tide errors. This test does not read measured air pressure.

## Prediction

All three alternatives miss the long-range requirements despite early improvements.

## Decision

Retain three days as the slow reference and test a short pulse separately.

## Limitations

The offshore water anomaly can contain several processes. Its amplitude is not direct evidence for a pressure change.

Historical measurements can have been revised. First receipt is unverified. No deployment.

## Reproduction

Rebuild the station inputs and paired reports using the linked reproduction guide. The input receipt identifies every source response. Review the registered comparison rules before interpreting results.

## Record history

- 2026-12-29 · Registered hypotheses, calendar and acceptance rules before the calculation.
- 2026-12-29 · Retain three days as the slow reference and test a short pulse separately.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/strait-pressure-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/strait-pressure-20261229.json)
