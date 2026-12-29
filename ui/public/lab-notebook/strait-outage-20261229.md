# Does one fouled tide station have to cost a whole Bay forecast?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/strait-outage-20261229.html) · Bay and coastal interfaces · 2026-12-29 · completed

Keeping one fouled station out of the other stations’ initialization preserves much more of the forecast calendar.

## Question

What remains if the San Francisco station and each other gauge with missing readings are unavailable at issue?

## Method

The registered transfer support audit found no verified January–June 2024 San Francisco stage records, with the hourly archive resuming on July 25. NOAA’s station notice attributes the January–July problem to local sediment. Preserve the original transfer as a historical replay of records the archive serves. Add a conservative sensitivity that treats the entire month of July as unavailable. This decision follows the support audit before inspection of the transferred scores.

Use the frozen 15-constituent control and primary 56-line tide with three-day offsets, with the same 59-day, three-day and lunar-day availability tests independently at each gauge. Do not fill San Francisco from a neighboring observation. Score the six stations with San Francisco omitted from both input and target throughout in both years. Retain each site’s own launches and a separate intersection across all six. Compare the independent observations against controls, raw NOAA harmonic and our equal-offset diagnostic. Compute the San Francisco-only score separately after excluding the entire January–July observation interval. Include the frozen pre-issue delay and spacing checks.

Apply the same six-station intersection to the already registered weather correction when enough starts qualify, keeping the original seven-station eligibility test. Pressure remains a different instrument, with separate flags, at San Francisco. Decline any extra station selected for apparent performance.

## Measured

Use UTC origin 09, one launch every 72 h from 2 April to 17 October 2023 for development, then the identically scheduled transfer from 2 April to 15 December 2024. Also include every November 1–December 15 launch at 09 UTC in a separate matched-cycle panel on transfer. Targets are hours 1 to 336. Require at least 20 of the last 25, 58 of the last 72, and 85% of 59 days of valid historical readings. No observation more recent than one hour before issue. Ignore flagged observations in the main results. Record sensitivity to finite flagged targets and to a five-hour input delay. No information from the published tide enters our calculation.

Control is the repository Bay extension’s tidal fit at each gauge on the 2022 calendar, omitting flow and wind in every arm, plus the stage residual averaged over the preceding 72 hours. This isolates extension physics. It is not a rerun of the production SFBOFS field or a calibrated forecast of runoff. Also show the unadjusted harmonic fit, holding the last reading, and published CO-OPS predictions on the same clock, location and local MLLW datum. All candidates use the same fixed observation mask and previous cutoffs. No assumed cross-station equality of MLLW.

Score paired RMSE in metres, MAE, signed bias, per-day results and errors over hours 1–48, 49–168, 169–336 and 313–336. Use equal stations. Record adverse site changes, sparse support, within-launch de-meaned tide RMSE and signed range error separately. Require 90% of times per station per band. A candidate may be recommended only after an improvement in both years by at least 1% in whole and second-week station-mean RMSE, no worse first 48 hours or last day, no station worse than 5% in any band, positive overall change on 15-day spaced launches, plus no loss of overall gain under delayed inputs and on all finite target readings. Report dependence on any one station, observed variability across launches and any loss to the published tide. No replacement or live release. Decline a competitor win unless the matched error is smaller, and distinguish a relative RMS reduction from absolute error. Overlap and shared sensors limit significance.

Count unavailable starts and avoid treating a missing reading as forecast error. Report gains on earlier and later dates separately and preserve any missing station. The six-station reconstruction must reproduce the original arms to numerical precision on overlapping issues. Keep any result developmental.

## Results

NOAA flags January through July 2024 at San Francisco after sediment altered conditions at the gauge. The original shared start rule allows 27 of 86 dates. Removing all July inputs leaves 25 shared dates at seven stations and 62 across the other six.

On the 62 six-gauge starts, the 14-day comparison goes from 9.35 to 6.93 cm. Independent station calendars give 9.51 to 7.27 cm. Individual gauges still require sufficient target coverage.

## Physics

An instrument affected by local sediment can stop representing surrounding water. No missing or suspect observation was replaced with a model prediction.

## Prediction

Availability is different from accuracy. The original locked panel stays unchanged, including the two launches possibly affected by late-July history.

## Decision

Keep the outage-separated diagnostic and the explicit excluded months for subsequent weather work.

## Limitations

This transfer was chosen after learning the station gap. An instrument affected by sediment need not represent the larger coast. Missing data can correlate with severe conditions.

Historical measurements can have been revised. First receipt is unverified. No deployment.

## Reproduction

Rebuild the station inputs and paired reports using the linked reproduction guide. The input receipt identifies every source response. Review the registered comparison rules before interpreting results.

## Record history

- 2026-12-29 · Registered hypotheses, calendar and acceptance rules before the calculation.
- 2026-12-29 · Keep the outage-separated diagnostic and the explicit excluded months for subsequent weather work.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/strait-outage-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/strait-outage-20261229.json)
