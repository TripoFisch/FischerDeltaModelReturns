# Does the thermal tide at the gate also carry a signal of marine water?

Can the predictable tidal part of a local thermometer improve a two-week prediction of specific conductance near the gate?

## Design

Use the common 15-minute A8 records, sensor rules and two launches in each year from the registered temperature study. An eligible issue needs 80% primary training for both variables and 80% conductance scoring. The clock inventory allows at most one complete launch. Keep every gap visible. Use no observed future temperatures, conductivity-to-salinity conversion, outside weather or tidal boundary.

Compare holding the final conductance, the last day average and the 14-day mean with intercept plus fixed lunar harmonics, the same with the solar cycle, 48 hour relaxation of a final-day offset, and fading anomalies. As a deliberately constrained alternative estimate a single slope from the same-time relation between prelaunch conductance and the fitted local 12.420601 and 25.81934 hour thermal signal. Use only the predicted tidal component to project the fitted slope after launch. To test a changing path, instead use the signed local tidal tendency, or both tidal component and tendency.

Use common nominal bins and repeat under alternative clocks, input ages, flags and removal of isolated suspect changes. Check error in absolute units, mean, oscillation, high and low readings and late leads. Retain units of specific conductance. Do not equate temperature phase and current direction.

## Evidence and decision

Require at least two separately supported issues and lower RMSE than the last reading and the tide-only prediction on each to consider further on the evidence alone. Keep all methods descriptive when support is smaller.

## Calendar and protection

Sturgeon 2.1.3 on the designated local Proxmox guest, one CPU and 3 GiB. Use only the archived 2016–17 Alviso stations and at most eight bounded HTTPS GRIB files from the public NOAA GEFSv12 retrospective bucket, capped at 260 MB total. Separate offline numerical analysis from public retrieval. No further USGS requests, 2025, C97, protected dates, current operational data, publication or deployment.

## Limits

Only one side of the structure has gauges in this comparison. Solar heating, evaporation, storage, freshwater input and matrix effects can all change conductance independently of the tidal temperature cycle.
