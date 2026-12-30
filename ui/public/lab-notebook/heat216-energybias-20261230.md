# Do measured weather errors explain the remaining shared water-temperature error?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/heat216-energybias-20261230.html) · Bay-Delta water temperature · 2026-12-30 · completed

Air forecast errors tracked much of the shared water-temperature error. Wind, humidity and cloud errors showed weaker relationships.

## Question

Are the common warm and cold misses in the water preceded by surface heat errors at independent weather instruments?

## Method

A short-lived air temperature or humidity forecast error can produce a multi-day thermal departure. A phase error in sunlight can disappear when averaged over a day. Evaluate the prior, unchanged heat law at the same water temperature in both weather cases to isolate the atmospheric difference. This is a signed-error check after the forecasts are frozen. No new forecast can consume measured later weather.

## Measured

Pair simultaneous airport air and dew temperatures, wind and cloud within 30 minutes of the original forecast times, with a 15-minute sensitivity. Compare signed daily errors and use no future observation as a forecast input.

## Results

Registered before comparing these estimates.

On 94 usable daily groups, the two-day heat discrepancy correlated 0.49 with signed physical-estimate errors at six locations, 0.60 at ten and 0.45 at newly located sensors. Tightening the weather match to 15 minutes changed each by less than 0.003.

Corresponding air-temperature error correlations were 0.58, 0.70 and 0.66. In the ten-site group, substituting air temperature alone gave 0.70, compared with 0.11 for dew point, 0.05 for wind speed and 0.12 for cloud.

## Physics

These associations use the same simulated water temperature, solar location and pressure for each heat calculation. Error in air temperature can affect both heat exchange and the surrounding river system. Correlation does not attribute the whole discrepancy to the atmosphere.

## Prediction

The weather observations were opened only for retrospective comparison. They cannot inform a previously issued forecast.

## Decision

Prioritize launch-time regional air guidance. Do not apply the realized errors to any forecast.

## Limitations

No established timely water receipts, instrumental uncertainty guarantees or timing-matched competitor forecast. Keep every protected period closed.

The later positions are map projections rather than surveyed sensor depths. Some sites have only one or three usable launches. Hourly observations never receive extra weight by interpolation. These are retrospective estimates of sensor temperatures.

Measured airport clouds and wind may differ from those over water. The analysis omits independent precipitation and variable pressure errors. Consecutive daily errors are correlated.

## Reproduction

Run python -IB tools/validation/heat216_tidal_20261230/audit_energybias.py from the repository root to recheck the paired evidence. The reconstruction guide lists the earlier archive dependencies and replay commands.

## Record history

- 2026-12-30 · Registered the study before evaluating its new estimates at 2026-12-30T18:13:36.358575+00:00.
- 2026-12-30 · Prioritize launch-time regional air guidance. Do not apply the realized errors to any forecast. Recorded at 2026-12-30T18:23:11.249206+00:00.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/heat216-energybias-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/heat216-energybias-20261230.json)
