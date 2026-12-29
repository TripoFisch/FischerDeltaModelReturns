# What past weather inputs could drive Alviso water temperature?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/alviso-weather-20261229.html) · Bay and coastal interfaces · 2026-12-29 · completed

All four NOAA historical air reforecasts cover the full 336 hours. They were archived after the dates being simulated.

## Question

Do four matching NOAA temperature reforecasts have complete, checkable forecast clocks for the historical field series?

## Method

Request only the GEFSv12 retrospective control member’s 2 m air temperature at 00 UTC on 15 and 29 July in 2016 and 2017. Use the [NOAA archive description](https://noaa-gefs-retrospective.s3.amazonaws.com/Description_of_reforecast_data.pdf). For each initialization fetch the two files covering days 1–10 and days 10–16. Record dates of retrieval and storage, checksums, URLs, lead times, resolution and units. This is a model reforecast prepared after the event. It does not establish what forecast was issued or when the forcing was available.

Require a single matching cycle in each file, correct lead and valid epochs and a plausible time series at both actual meter locations. Retain both the nearest grid point and a local bilinear estimate. Inspect the temporal and spatial grid change after day 10 explicitly. Do not turn °C into K or reinterpret a meter reading as the underlying weather. Use the native 3-hour and 6-hour leads. If the first lead is positive, hold it back to launch for the forcing. Do not extrapolate past the last verified lead.

Freeze selection and keep the 2017 water data sealed. Failed file or support checks remove the affected forcing on that issue. No other archive or date search is permitted within this study.

## Measured

Require coverage through 336 hours and no gap longer than six hours before scoring a complete 14-day weather-assisted replay. Keep unsupported issue and field combinations visible. Preserve source hashes and small point series only.

## Results

The eight files totaled 161,554,278 bytes. Each pair contained 80 fine-grid and 24 coarse-grid times. The calculation used 96 forecast leads per issue through hour 336.

The extraction checked the control member, issue, validity time, 2 m air-temperature field, Celsius units and sampling coordinates. Both sites share their nearest cells. Separate bilinear weights were retained.

The first three-hour forecast supplies the initial interval. At hour 240 the 0.25° grid and three-hour cadence give way to a 0.5° grid every six hours.

## Physics

The model provides a complete experimental forcing. The nearest-cell and interval changes challenge a coastal interpretation.

## Prediction

GEFSv12 retrospective forecasts have no verified issue-time publication history for 2016 or 2017. These cannot establish issued forecast gains.

## Decision

Use the four complete forcing series as retrospective inputs only. Retain calendar and grid sensitivity in every claim.

## Limitations

The grid is very coarse for this estuary. Reanalysis initial conditions, grid-cell mixing and unknown publication latency exclude any claim of real-time forecast skill.

A physical model test cannot authorize an operational change. No deployment.

## Reproduction

Run quickcheck.py for the compact numerical audit, then use the linked replay guide for the complete computation. The input index distinguishes historical publications, station files and code identities.

## Record history

- 2026-12-29 · Registered hypotheses, calendar and acceptance rules before the calculation.
- 2026-12-29 · Use the four complete forcing series as retrospective inputs only. Retain calendar and grid sensitivity in every claim.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/alviso-weather-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/alviso-weather-20261229.json)
