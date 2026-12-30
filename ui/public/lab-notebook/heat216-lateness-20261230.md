# Do the gains survive delayed thermometer readings?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/heat216-lateness-20261230.html) · Bay-Delta water temperature · 2026-12-30 · completed

A one-hour delay only slightly changed the average historical gain, but first-hour errors more than doubled. None of the archived observations had a verified timely receipt.

## Question

Can the local and pooled point forecasts still improve when every verification instrument is fifteen to sixty minutes late at launch?

## Method

A networked point estimate must be recomputed from records already observable at issue. The channel forecast has no recent input from these thermometer sites. The previous assimilation at hour minus 143 precedes all delays here.

## Measured

Pair exact quarter-hour temperature measurements from six Delta sites on seven historical development starts, August through November 2026. Compare the leading previous point method, the simulated channels and holding on the same observations.

## Results

Registered before comparing these estimates.

The earlier point control reconstructed at zero delay to within 0.00000000000003°C. On the common measured temperatures, simple pooling, the earlier local estimate and holding scored 0.51111, 0.54180 and 0.84688°C respectively.

At delays of 15, 30 and 60 minutes, arithmetic pooling scored 0.51175, 0.51248 and 0.51397°C. Equally delayed local estimates scored 0.54211, 0.54233 and 0.54315°C. Holding scored 0.84896, 0.85092 and 0.86887°C.

First-hour error rose from 0.03971°C to 0.08304°C across the delay range. At one hour of delay the available second week scored 0.59616°C against 0.64187°C locally and 0.98987°C for holding. Rio Vista lost 0.00509°C against the delayed local method.

Changing values excluded by the delay left the rebuilt predictions unchanged. The strict availability check found no eligible archived inputs at issue time.

## Physics

Older starting temperatures mainly affect early leads in this replay. Agreement of the delayed forecasts cannot prove that measurements, weather or model trajectories reached the forecaster in time.

## Prediction

The numerical screening passed under these delays. Actual publication remains unverified for all seven starts.

## Decision

Keep the bounded implementation as an offline research tool. Require independent receipt evidence before prospective use.

## Limitations

No independent season, timely water observation receipts, instrument calibration error bounds or timing-matched competitor forecast. Keep every protected period closed.

Only selected point inputs move in this delay test. It cannot reconstruct earlier revisions of the underlying hydrology, forecasts or gauge values.

## Reproduction

Use the private reconstruction commands in the guide and check each source receipt. From the repository root run python -I tools/validation/heat216_margin_20261230/judge.py lateness to recheck paired reductions, control errors, omissions and decision gates using the public evidence.

## Record history

- 2026-12-30 · Registered the study before evaluating its new estimates at 2026-12-30T15:27:49.448963+00:00.
- 2026-12-30 · Keep the bounded implementation as an offline research tool. Require independent receipt evidence before prospective use. Recorded at 2026-12-30T15:36:57.104480+00:00.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/heat216-lateness-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/heat216-lateness-20261230.json)
