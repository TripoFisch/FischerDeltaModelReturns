# How costly is the last thermometer reading?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-thermal-issue-noise-20261228.html) · Bay-Delta water temperature · 2026-12-28 · completed

Smoothing at issue helped the rivers because of a single station.

## Question

Does anchoring a fortnight of predictions on a single observed hour amplify brief errors or incomplete tide removal?

## Method

Keep the existing seven-day cycle and donor solar term. Reconstruct the starting level by removing that fitted cycle from each prior hour. Compare the median of the last 5 hours, the median of the last 25 hours and a straight line extrapolated only to the issue reading using the last 25 hours. For the five-hour case require at least three samples. Evaluate separate measurements against the predicted last value from a fit ending earlier. Keep every observation in the benchmark.

## Measured

Apply delta-thermal-anomalies gates, including worst station and calendar month, plus range diagnostics. Report the fraction of the total change due to each site and repeat without the largest contributor. No gauge deletion.

## Results

The 25-hour median reduced daily river error 5.15% while interior error rose 2.08%. Removing the dominant contribution reversed the aggregate gain, to a 3.19% increase.

A shorter median lost 0.45% inside the Delta and trend extrapolation lost 4.76% on the rivers.

## Physics

A bad starting value can propagate for two weeks. Systematic smoothing can also suppress a genuine thermal change.

## Prediction

The result did not generalize to both groups.

## Decision

Reject broad smoothing and isolate the Freeport contribution.

## Limitations

Use Sturgeon 2.1.3 plus bay_thermal_year_20261227/annualheat.json and annualheat.npz and the fixed bay_seasonal_heat_20261228/summer.json control. Historical measurement cutoffs at 08 UTC daily July 1 through November 19, 2026. Only six interior and six inflow series. Require identical eligible dates, at least 18 matched hours per verification day and successful poison and control tests. Weather after issue and protected reserve data are unavailable to the methods. No matching DSM2 temperature series. Operational receipt support is inadequate. No deployment.

Historical availability is determined by measurement time. Operational lead time and fish behavior are unverified. No matching competitor forecast is available for these temperature tests.

## Reproduction

Use the temperature section in reproduce.md and the input hashes in receipts.json. The calibrated method is optional. Keep measurement-time evaluation separate from live operations.

## Record history

- 2026-12-28 · Registered before evaluating the new candidate.
- 2026-12-29 · Closed the record after the research guest checks. Reject broad smoothing and isolate the Freeport contribution.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-thermal-issue-noise-20261228.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-thermal-issue-noise-20261228.json)
