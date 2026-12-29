# What past weather inputs could drive Alviso water temperature?

Do four matching NOAA temperature reforecasts have complete, checkable forecast clocks for the historical field series?

## Design

Request only the GEFSv12 retrospective control member’s 2 m air temperature at 00 UTC on 15 and 29 July in 2016 and 2017. Use the [NOAA archive description](https://noaa-gefs-retrospective.s3.amazonaws.com/Description_of_reforecast_data.pdf). For each initialization fetch the two files covering days 1–10 and days 10–16. Record dates of retrieval and storage, checksums, URLs, lead times, resolution and units. This is a model reforecast prepared after the event. It does not establish what forecast was issued or when the forcing was available.

Require a single matching cycle in each file, correct lead and valid epochs and a plausible time series at both actual meter locations. Retain both the nearest grid point and a local bilinear estimate. Inspect the temporal and spatial grid change after day 10 explicitly. Do not turn °C into K or reinterpret a meter reading as the underlying weather. Use the native 3-hour and 6-hour leads. If the first lead is positive, hold it back to launch for the forcing. Do not extrapolate past the last verified lead.

Freeze selection and keep the 2017 water data sealed. Failed file or support checks remove the affected forcing on that issue. No other archive or date search is permitted within this study.

## Evidence and decision

Require coverage through 336 hours and no gap longer than six hours before scoring a complete 14-day weather-assisted replay. Keep unsupported issue and field combinations visible. Preserve source hashes and small point series only.

## Calendar and protection

Sturgeon 2.1.3 on the designated local Proxmox guest, one CPU and 3 GiB. Use only the archived 2016–17 Alviso stations and at most eight bounded HTTPS GRIB files from the public NOAA GEFSv12 retrospective bucket, capped at 260 MB total. Separate offline numerical analysis from public retrieval. No further USGS requests, 2025, C97, protected dates, current operational data, publication or deployment.

## Limits

The grid is very coarse for this estuary. Reanalysis initial conditions, grid-cell mixing and unknown publication latency exclude any claim of real-time forecast skill.
