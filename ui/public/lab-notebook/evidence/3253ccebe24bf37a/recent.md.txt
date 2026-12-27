# Can the last day of warming or cooling improve habitat temperatures?

27 December 2026 UTC on `7f5a3a1ccf79411e114f0e226b02d141c2c3f7b2`. Registered after seeing
the [earlier historical errors](../harbor_heat_20261227/README.md).
The earlier fitted forecast averaged three days of temperature. It
helped in week two but lagged at short leads. Test one correction
to days 1–3 only. Preserve the exact prior forecast for days 4–14.
The recent window is a development check. This is a replay of a
habitat input, with no claim about fish, issued forecasts or skill
against other systems. No 2026 outcomes. No production changes.

Use the same three NOAA stations, same hours, calendars, quality
control, missingness and matched starts as in the [original
plan](../harbor_heat_20261227/decay.md). Use the original receipt
and unflagged temperatures in [stations.json](../harbor_heat_20261227/stations.json).
Fit 2010–19 only. Do not use 2020. Replay at 23 UTC every seven days
from January 5 through December 16 of each year in 2021–25, at two
and six hours assumed delay. Later revisions are possible. All input
times at or before cutoff. Evaluate stations and delays separately.
The first target date sets the season.

For each station, delay, season and lead 1–3, regress the observed
error (observed minus the original fitted prediction) on two features.
Take the last 24 hours' mean anomaly minus the last 72 hours' mean
anomaly and the last six hours' mean anomaly minus the 24-hour value.
Use the original rule for anomalies. Require 19 of 24 hours and
58 of 72. If fewer than four of six hours are clear, use zero for
the second feature. Fit without intercept with a penalty of 0.01
times the squared coefficient norm added to mean squared error.
Require at least 100 pairs and five years at each fit. Cap the total
correction at ±2 °C. No alternate fit in this test.

Compare with the original fitted decay, the fixed decay and holding
the last reading independently at the same starts. Check late
coverage including the previous Bergen spring failure. Require six
starts in each season in at least three later years. Report RMSE,
bias, signed 10th to 90th percentile errors, distinct target dates
and errors in the existing temperature factor for striped bass.
Report all 14 days and the original bands. Verify all old scores.
A passing station requires at both delays, for days 1–3, at least
5% lower RMSE than each control, no more wrong ratings, lower RMSE
in a majority of represented years, and no early lead or early season
more than 5% worse. In both later bands require no change from
fitted and lower RMSE than holding. Passing supports a separate
prospective experiment only. No other station gains approval by
association. Keep misses, exclusions and uncertainties visible.
