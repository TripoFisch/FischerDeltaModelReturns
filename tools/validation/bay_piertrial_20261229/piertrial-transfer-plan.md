# Does the heat-budget correction survive an independent June forecast?

Does the prior-fortnight energy balance beat the controls with historical issued weather at both Bay piers?

## Design

Hold all model formulas and numerical settings fixed from the prior 2016–17 study. Use 06 UTC on 9 June 2023 and 2024. Fit only the preceding 14 days from 26 May 06 UTC, score to 23 June 06 UTC exclusive. Keep NOAA water_temperature at San Francisco and Alameda. Require correct names, positions, time zone, units, quality flags, unique timestamps, 80% minimum coverage of history, last day and targets and an observation within one hour of issue. Primary measurements use minutes 0, 12, 30, 42 at actual timestamps. Never fill missing water.

Compare 14-day root mean square error and exposure at the same readings. Keep holding the latest, two previous air references, slow and Gate exchange as controls. The primary candidate uses the storage balance with its ±150 W/m² bound. Include all alternate controls from the earlier study. Keep 2016–17 previously inspected results outside these scores. Verify the historical predictor gives identical traces after hiding the target temperatures.

Repeat the original clock tests and weather variants. The launch changes from 00 to 06 UTC so evaluate the same daily energy on launch-relative 24-hour periods, using the calendar date of the start as before. Verify one prior-day and next-day solar perturbation and a three-hour prior cutoff. Retain unsupported stress cases.

## Evidence and decision

Require lower pooled error, lower second-week error, lower error per station and per year than the two air controls and slow. Require all individual gains against holding the last measurement. Allow no loss over 0.1°C on any launch or second week relative to the day-one method. Require no additional hot, cold or above-24 degree-hour errors. Repeat the paired comparison on all supported stress cases.

## Calendar and protection

Reserve the new May and June pier thermometer readings in 2023 and 2024 until every calculation and selection rule is frozen. No new GEFS data, USGS requests, 2025, C97 or other protected dates. Public water_temperature only, at most four requests, each at most five million bytes and separated by at least five seconds. No retry after a failed response. Replay raw records privately. Use a single CPU and 3 GiB on the local Proxmox guest. Retain all misses and leave all releases unchanged.

## Limits

Two launch dates share weather across stations. Gauge timestamps establish observation time only. There is no operational head-to-head water temperature forecast, no calibrated confidence interval and no authority to promote from four cases.
