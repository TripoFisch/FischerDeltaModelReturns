# What can the last measured weather tell us before the forecast?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/energy-flux-weather-20261229.html) · Bay-Delta water pathways · 2026-12-29 · completed

Persisting the last wind contribution helped Delaware, but lost the short-term comparison at San Francisco.

## Question

How long could a setup or local wind response matter without any later wind or sea level data?

## Method

Keep the setup, wind and paired regressions from the mechanism study. Use only the final available hourly vector strictly before launch, requiring it be no older than two hours. Hold the inferred contribution fixed or let it decay toward zero with a six-hour or 25-hour e-folding time. In each case compare to the same 28-day signed turning forecast on all valid current observations, without requiring later weather for scoring. This test assumes immediate provisional access to later archived readings.

## Measured

Require lower RMS in both regions in the first six hours, first day, first five days and full period, a lower Cape Henlopen full-period error than the joint slack model and no station decline above 5%. Report deterioration beside any gains. An effect with observed later weather is insufficient for a forecast.

## Results

The final weather vectors were one hour old. Holding the wind contribution reduced six-hour mean error in Delaware from 10.31 to 9.70 cm/s, and 14-day error from 10.01 to 9.78. In the four Bay surveys these increased from 8.70 to 8.94 and 8.55 to 8.56.

At the Cape the constant contribution brought 10.26 down to 9.79 cm/s. The 6- and 25-hour decay estimates gave 10.24 and 10.19. All exceeded the joint current control at 9.75.

Persisting setup alone increased the Cape error to 17.18 cm/s. Decay over six hours limited the error to 10.45. None of the three paired conditions beat the control across both regions and all forecast lengths.

## Physics

A persistent local wind may mimic a slow bias during one fortnight. Setup can change too quickly to hold its contribution fixed.

## Prediction

No input from later hours entered this test. The archived data could have been revised after the simulated launch.

## Decision

Reject the persistent and decaying changes. Do not present later measured weather as a forecast.

## Limitations

Use the four June 2012 San Francisco surveys SFB1205 through SFB1208 with NOAA station 9414290, and DEB2101 and DEB2102 with Lewes 8557380 for their own 2021 dates. Each earlier 28-day record supplies a 21-day fit and a seven-day calibration. Verify on the original 14-day window, solely as development. Public historical observations are final products, with no claim that they were issued at that time. Keep all data at UTC, shore winds separate from offshore currents and gauge predictions separate from measured sea level. No DSM2 counterpart or new holdout.

## Reproduction

Use the study guide and pinned inputs. Preserve the case clocks, station exclusions and earlier controls. Recreate intermediate arrays in separate private scratch.

## Record history

- 2026-12-29 · Registered the method and acceptance tests before looking at its results.
- 2026-12-29 · Recorded the results and the decision. No deployed settings changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/energy-flux-weather-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/energy-flux-weather-20261229.json)
