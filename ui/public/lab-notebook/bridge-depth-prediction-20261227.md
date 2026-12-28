# Can we predict the salt difference between the two bridge depths?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/bridge-depth-prediction-20261227.html) · Delta salinity · 2026-12-27 · completed

The tidal fit improved absolute error by only 10 µS/cm and increased RMS error from 2,089 to 2,190 on 1,328 pairs.

## Question

Can the previous week predict the changing lower-minus-upper conductivity at the bridge itself?

## Method

Use USGS 11455780 simultaneous readings. Compare the M2 and K1 fit in the layered inlet test at its own sensor pair with the previous seven-day contrast mean and holding the last paired difference. Fit the intercept and tides once, bounded by the training range.

## Measured

Measure prediction error in µS/cm and compare each lead group with the weekly mean. Do not interpret a positive result as validation of water transport.

## Results

The tidal fit improved absolute error by only 10 µS/cm and increased RMS error from 2,089 to 2,190 on 1,328 pairs.

The measured difference fell from 3,972 to 2,942 on average. Persisting the last reading cost 2,441 in absolute error.

## Physics

The vertical contrast changed beyond the tidal pattern fitted before issue.

## Prediction

The small absolute gain came with larger early errors and worse RMS.

## Decision

Do not carry the fitted contrast through the forecast.

## Limitations

Only one historical event, with revised observations, overlapping starts and no matched competing forecast. Availability by issue time is unverified.

## Reproduction

Use the attached field report for commands, revision, data requirements and cutoffs. Check the archived summaries offline. Full extraction requires the original files. Use the preserved historical snapshots for exact comparisons.

## Record history

- 2026-12-27 · Registered on December 27 before testing this question.
- 2026-12-27 · Results checked on 27 December UTC. Do not carry the fitted contrast through the forecast.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/bridge-depth-prediction-20261227.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/bridge-depth-prediction-20261227.json)
