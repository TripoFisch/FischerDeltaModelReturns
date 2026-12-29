# Do the mapped flats distort the astronomical tide?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/strait-storage-20261229.html) · Bay and coastal interfaces · 2026-12-29 · completed

A filling-rate term performs better than mapped volume alone, but the incremental benefit is too small.

## Question

Does the amount of shallow water that can flood change the phase or shape of local tides?

## Method

Use each station’s MLLW to NAVD88 offset and the mapped tidal storage levels and volumes in sf-bay-delta/marsh_storage.json, aggregated by the NOAA station used to build each pool. Exclude pools attached to other gauges. Verify monotonicity and bounded interpolation. Use the registered annual fit and 59-day grouped phase model plus the unmodified 72-hour offset as the reference. Draw the measured shore plan in projected coordinates.

Try a reversible level effect proportional to local predicted stored water. Fit its one coefficient against the previous 59 days after projecting away existing tidal columns. The first alternative uses a centered one-hour estimate of the filling rate, evaluated entirely on the predicted level curve. The second separates filling and emptying rates and adds the volume term. Use the same projection and fit a separate response for each gauge. No mapped storage or no independent signal means zero correction. Remove the recent mean of the correction to preserve common stage setup. These operators estimate how the shape of the tide responds to storage, without inventing or draining volume in the transport solver.

## Measured

Use UTC origin 09, one launch every 72 h from 2 April to 17 October 2023 for development, then the identically scheduled transfer from 2 April to 15 December 2024. Also include every November 1–December 15 launch at 09 UTC in a separate matched-cycle panel on transfer. Targets are hours 1 to 336. Require at least 20 of the last 25, 58 of the last 72, and 85% of 59 days of valid historical readings. No observation more recent than one hour before issue. Ignore flagged observations in the main results. Record sensitivity to finite flagged targets and to a five-hour input delay. No information from the published tide enters our calculation.

Control is the repository Bay extension’s tidal fit at each gauge on the 2022 calendar, omitting flow and wind in every arm, plus the stage residual averaged over the preceding 72 hours. This isolates extension physics. It is not a rerun of the production SFBOFS field or a calibrated forecast of runoff. Also show the unadjusted harmonic fit, holding the last reading, and published CO-OPS predictions on the same clock, location and local MLLW datum. All candidates use the same fixed observation mask and previous cutoffs. No assumed cross-station equality of MLLW.

Score paired RMSE in metres, MAE, signed bias, per-day results and errors over hours 1–48, 49–168, 169–336 and 313–336. Use equal stations. Record adverse site changes, sparse support, within-launch de-meaned tide RMSE and signed range error separately. Require 90% of times per station per band. A candidate may be recommended only after an improvement in both years by at least 1% in whole and second-week station-mean RMSE, no worse first 48 hours or last day, no station worse than 5% in any band, positive overall change on 15-day spaced launches, plus no loss of overall gain under delayed inputs and on all finite target readings. Report dependence on any one station, observed variability across launches and any loss to the published tide. No replacement or live release. Decline a competitor win unless the matched error is smaller, and distinguish a relative RMS reduction from absolute error. Overlap and shared sensors limit significance.

Each storage alternative must also beat its grouped no-storage reference by those thresholds. Document which areas are actually represented. The published geometry postdates the measurements and makes this a historical geographic sensitivity.

## Results

Relative to a grouped tide fit, 14-day errors change from 8.52 to 8.46 cm in 2023 and from 9.46 to 9.43 cm in 2024 for filling rate.

Mapped volume gives 8.60 and 9.42 cm. Separate filling and draining give 8.60 and 9.37 cm.

## Physics

Volume and its time derivative represent different effects. The mapped pool set is incomplete and may share a distant gauge.

## Prediction

The small gains fall below the threshold against the grouped fit. Adding storage directly could count the same water twice.

## Decision

Reject this station-level correction. Keep storage in the physical geometry investigation.

## Limitations

The DEM and mapped mouths describe a static inventory. A fitted response is a test of a mechanism, not a measured flow or a verified historical shoreline.

Historical measurements can have been revised. First receipt is unverified. No deployment.

## Reproduction

Rebuild the station inputs and paired reports using the linked reproduction guide. The input receipt identifies every source response. Review the registered comparison rules before interpreting results.

## Record history

- 2026-12-29 · Registered hypotheses, calendar and acceptance rules before the calculation.
- 2026-12-29 · Reject this station-level correction. Keep storage in the physical geometry investigation.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/strait-storage-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/strait-storage-20261229.json)
