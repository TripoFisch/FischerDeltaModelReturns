# Can a noisy anchor be detected before a forecast?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-thermal-resistance-20261228.html) · Bay-Delta water temperature · 2026-12-28 · completed

Limiting changes generally did too little or changed the wrong readings.

## Question

Can we correct an unsupported jump without removing actual weather?

## Method

Compute one-hour forecast innovations from the de-cycled temperatures and compare the final change to the preceding six days. Use median and normalized median absolute deviation with a 0.1°C floor. Compare a three-scale cap on the final innovation, an isolated robust level from a 25-hour straight line applied only beyond that cap, and a continuous correction weighted by the line residual variance versus the last-hour innovation. Apply the same method at each site without dropping measurements.

## Measured

Require original overall, lead, site and monthly checks. Show flag errors, both signs of change and affected issue counts. Evidence for an unstable anchor does not establish sensor failure.

## Results

The cap, isolated-outlier adjustment and combination raised river error by 0.028%, 0.111% and 0.280%.

Interior errors fell 0.010%, 0.030% and 0.116%. These small gains came with the inflow penalties.

## Physics

A short excursion and a long exact plateau require different checks.

## Prediction

No rule consistently improved the station groups.

## Decision

Reject universal clipping and replacement.

## Limitations

Use Sturgeon 2.1.3 plus bay_thermal_year_20261227/annualheat.json and annualheat.npz and the fixed bay_seasonal_heat_20261228/summer.json control. Historical measurement cutoffs at 08 UTC daily July 1 through November 19, 2026. Only six interior and six inflow series. Require identical eligible dates, at least 18 matched hours per verification day and successful poison and control tests. Weather after issue and protected reserve data are unavailable to the methods. No matching DSM2 temperature series. Operational receipt support is inadequate. No deployment.

Historical availability is determined by measurement time. Operational lead time and fish behavior are unverified. No matching competitor forecast is available for these temperature tests.

## Reproduction

Use the temperature section in reproduce.md and the input hashes in receipts.json. The calibrated method is optional. Keep measurement-time evaluation separate from live operations.

## Record history

- 2026-12-28 · Registered before evaluating the new candidate.
- 2026-12-29 · Closed the record after the research guest checks. Reject universal clipping and replacement.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-thermal-resistance-20261228.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-thermal-resistance-20261228.json)
