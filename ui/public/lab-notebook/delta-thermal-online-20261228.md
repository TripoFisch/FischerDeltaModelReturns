# Can past forecasts tell us which heat process to trust?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-thermal-online-20261228.html) · Bay-Delta water temperature · 2026-12-28 · completed

Previously verified forecast errors did not identify a useful combination.

## Question

Can weights learned from completed forecasts capture the change from summer to fall?

## Method

On every issue use the most recent 28 completed starts with day-14 verification already available. Fit a convex weight within station and lead day between delayed solar and a 25-hour hold. Require 14 complete lead errors. Alternatives pool leads by week or estimate a single equal-site weight across the group, with existing solar as fallback. No reuse of incomplete forecasts, future readings or weather.

## Measured

Use delta-thermal-anomalies gates. Check the learning cutoff independently for every contributing start. Include the first cold starts even when the forecast is unchanged.

## Results

The daily horizon model increased river and interior error by 4.16% and 8.36%. Weekly learning raised them 3.76% and 6.67%.

Pooling the lead times reduced these losses to 3.44% and 6.09%. Support followed the same daily measurement masks.

## Physics

Overlapping errors leave fewer independent weather episodes than the day count suggests.

## Prediction

Every weighting alternative failed.

## Decision

Reject the three adaptive combinations.

## Limitations

Use Sturgeon 2.1.3 plus bay_thermal_year_20261227/annualheat.json and annualheat.npz and the fixed bay_seasonal_heat_20261228/summer.json control. Historical measurement cutoffs at 08 UTC daily July 1 through November 19, 2026. Only six interior and six inflow series. Require identical eligible dates, at least 18 matched hours per verification day and successful poison and control tests. Weather after issue and protected reserve data are unavailable to the methods. No matching DSM2 temperature series. Operational receipt support is inadequate. No deployment.

Historical availability is determined by measurement time. Operational lead time and fish behavior are unverified. No matching competitor forecast is available for these temperature tests.

## Reproduction

Use the temperature section in reproduce.md and the input hashes in receipts.json. The calibrated method is optional. Keep measurement-time evaluation separate from live operations.

## Record history

- 2026-12-28 · Registered before evaluating the new candidate.
- 2026-12-29 · Closed the record after the research guest checks. Reject the three adaptive combinations.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-thermal-online-20261228.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-thermal-online-20261228.json)
