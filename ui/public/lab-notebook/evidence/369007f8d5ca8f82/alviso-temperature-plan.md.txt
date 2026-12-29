# Can a local tide and heating cycle beat holding water temperature for two weeks?

How much of the near-bed temperature error at Alviso can be reduced with information from before the launch?

## Design

Use a 14 day lookback at each station and issue 14 full days starting 00 UTC on July 15 and 29 in 2016 and 2017. A window is 1,344 nominal 15-minute bins in a half-open interval. Match predictions and observations using the registered 90 second clock rule. Use strictly earlier measurements, no gap filling. Exclude a stale launch when the last valid value is more than an hour old. Exclude training or evaluation support below 80%. For 2016 the feeder has no adequate lookback. Keep those gaps visible. Reserve 2017 both stations for the frozen transfer.

Controls are the final reading, the prior day mean and the 14 day mean. Compare local solar cycles of 24 and 12 hours, tidal cycles of 12.420601 and 25.81934 hours, and the combined harmonic fit. Fit over the preceding 14 days by least squares with an intercept. Predict a stationary cycle, a 48 hour relaxation of the final day mean residual, and a variant with linear decay to the 14 day mean at day 14. Restrict all fits to the launch record. These are local time-series candidates, not predictions of the regional hydraulic solver.

Track mean absolute and root mean squared error, signed bias, daily errors, errors by days 1–3, 4–7 and 8–14, and hottest-period error. Include a 24°C degree-hour measure on matched readings as a descriptive exposure statistic, never a species-specific threshold. Repeat with exact seconds, inclusive quality flags, removing flagged spikes, shifted clocks and stale input. Keep the same evaluation mask within each comparison. No credit for a model on unsupported dates.

## Evidence and decision

Select the lowest combined 2016 main-channel RMSE among models beating the last reading and previous day mean on both issues. Do not select on held-out temperatures. Require ≥5% lower pooled 2017 RMSE versus holding the last reading and the prior day mean, improvement at both stations, stability under alternative clocks and quality masks and no deterioration above 0.10°C on a complete issue. Report all alternatives. Keep as research only pending genuine observed launch histories.

## Calendar and protection

Sturgeon 2.1.3 on the designated local Proxmox guest, one CPU and 3 GiB. Use only the archived 2016–17 Alviso stations and at most eight bounded HTTPS GRIB files from the public NOAA GEFSv12 retrospective bucket, capped at 260 MB total. Separate offline numerical analysis from public retrieval. No further USGS requests, 2025, C97, protected dates, current operational data, publication or deployment.

## Limits

Archived values can be revised. A 15-minute timestamp gives no publication guarantee. The meter is a point near the bed with possible fouling. No fish stress, gate state, cross-section or issued forecast is identified.
