# Does the heat-budget correction survive an independent June forecast?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/piertrial-transfer-20261229.html) · Independent Bay pier temperature tests · 2026-12-29 · completed

Closing the previous fortnight’s heat budget helped at both reporting gauges but the required four-case test remains incomplete.

## Question

Does the prior-fortnight energy balance beat the controls with historical issued weather at both Bay piers?

## Method

Hold all model formulas and numerical settings fixed from the prior 2016–17 study. Use 06 UTC on 9 June 2023 and 2024. Fit only the preceding 14 days from 26 May 06 UTC, score to 23 June 06 UTC exclusive. Keep NOAA water_temperature at San Francisco and Alameda. Require correct names, positions, time zone, units, quality flags, unique timestamps, 80% minimum coverage of history, last day and targets and an observation within one hour of issue. Primary measurements use minutes 0, 12, 30, 42 at actual timestamps. Never fill missing water.

Compare 14-day root mean square error and exposure at the same readings. Keep holding the latest, two previous air references, slow and Gate exchange as controls. The primary candidate uses the storage balance with its ±150 W/m² bound. Include all alternate controls from the earlier study. Keep 2016–17 previously inspected results outside these scores. Verify the historical predictor gives identical traces after hiding the target temperatures.

Repeat the original clock tests and weather variants. The launch changes from 00 to 06 UTC so evaluate the same daily energy on launch-relative 24-hour periods, using the calendar date of the start as before. Verify one prior-day and next-day solar perturbation and a three-hour prior cutoff. Retain unsupported stress cases.

## Measured

Require lower pooled error, lower second-week error, lower error per station and per year than the two air controls and slow. Require all individual gains against holding the last measurement. Allow no loss over 0.1°C on any launch or second week relative to the day-one method. Require no additional hot, cold or above-24 degree-hour errors. Repeat the paired comparison on all supported stress cases.

## Results

Over 2,687 readings in held-out June windows, the day-one air control scored 0.610°C, the corrected estimate 0.580°C and holding the last water reading 0.841°C. Week two improved from 0.728 to 0.667°C.

San Francisco 2023 improved by 0.023°C and Alameda 2024 by 0.036°C. The correction won on both available dates and all 13 supported clock and forecast views against the day-one model. Removing the last three hours left no fresh input.

The Gate-only alternative was better in San Francisco and better in week two overall. The water archive has no support for the other two preregistered site-years.

## Physics

Prior heating errors implied around 86 and 87 W/m² of extra cooling. The contribution of local air and coastal water exchange is unresolved.

## Prediction

The historical reconstruction uses issued weather with archive evidence before launch, but observation arrival times remain unverified. Small improvements and missing records preclude a general claim.

## Decision

Retain the balance correction as a research candidate. Do not promote from these two launches.

## Limitations

Two launch dates share weather across stations. Gauge timestamps establish observation time only. There is no operational head-to-head water temperature forecast, no calibrated confidence interval and no authority to promote from four cases.

A station hindcast cannot authorize an operational change. No deployment.

## Reproduction

Run compare_june.py for the compact numerical audit, then use the linked replay guide for the complete computation. The input index distinguishes historical publications, station files and code identities.

## Record history

- 2026-12-29 · Registered hypotheses, calendar and acceptance rules before the calculation.
- 2026-12-29 · Retain the balance correction as a research candidate. Do not promote from these two launches.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/piertrial-transfer-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/piertrial-transfer-20261229.json)
