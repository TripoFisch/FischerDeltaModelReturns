# Do additional river thermometers improve downstream water temperature?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/heat216-donorheat-20261230.html) · Bay-Delta water temperature · 2026-12-30 · completed

A 48-reading admission rule excludes hourly data. The only eligible launch cannot establish downstream gains.

## Question

Can measured upstream and neighboring channel temperatures at issue repair forecast errors elsewhere when only the measured water volume receives extra heat?

## Method

The additional-observation comparison found several monitored channels with stronger thermal errors than those of the six original sites. Separate a real thermal state error from point representativeness by using a full diurnal and near-semidiurnal window. Apply observed differences to water already present in the measured channel, then let the existing transport solver move that water. Do not alter a river temperature boundary, discharge, transfer coefficient or a downstream channel directly.

## Measured

Pair exact quarter-hour temperature measurements from six Delta sites on seven historical development starts, August through November 2026. Compare the leading previous point method, the simulated channels and holding on the same observations.

## Results

Registered before comparing these estimates.

The first trial stopped before any score when it encountered zero eligible donors. The follow-up retained all such starts unchanged and checked exact array equality for each. The first six starts have 24 or 25 hourly observations at five stations rather than 48 or more quarter-hour records.

Only 19 November qualifies, using five additional donor channels. Weighted changes reduced the seven-start channel error from 0.81555 to 0.81549°C, and point error from 0.54180 to 0.54178°C. All changes occur in that one period. Inland channel error increased slightly.

The full difference produced a channel error of 0.81546°C and limiting changes to nearby transport cells gave 0.81554°C. No formulation passes the date, both-region or daily-change requirements.

## Physics

The trial accounts for the new thermal inventory on measured water and leaves all six verification channels untouched by the direct initialization. These small changes report numerical sensitivity and are below any demonstrated gauge precision.

## Prediction

The missing conditions are informative. There is no opportunity to improve five dates if new data are admitted on only one.

## Decision

Reject this sampling rule as a general update. Evaluate the independently registered hourly screen on unchanged observations.

## Limitations

No independent season, timely water observation receipts, instrument calibration error bounds or timing-matched competitor forecast. Keep every protected period closed.

The first five-minute checkpoint introduces the initialization after transport rather than rewriting previous state. No post-issue measurements drive the calculation. Historical receipt remains unproved.

## Reproduction

Run python -IB tools/validation/heat216_residence_20261230/audit_residence.py from the repository root to recheck the paired evidence. The reconstruction guide lists the earlier archive dependencies and replay commands.

## Record history

- 2026-12-30 · Registered the study before evaluating its new estimates at 2026-12-30T16:43:55.089621+00:00.
- 2026-12-30 · Reject this sampling rule as a general update. Evaluate the independently registered hourly screen on unchanged observations. Recorded at 2026-12-30T16:55:45.767905+00:00.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/heat216-donorheat-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/heat216-donorheat-20261230.json)
