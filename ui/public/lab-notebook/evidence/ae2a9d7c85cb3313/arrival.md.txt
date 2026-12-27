# Does upstream water add information about the next two weeks of river heat?

27 December 2026 UTC on revision `3804fc5d00aa0c262fcef6d8e9d047573f22be8c`. Registered after the
[paired coverage check](protocol.md) and before fitting or scoring. No changes
to production. A station replay only. Approval can be retrospective and the
archive does not say exactly what an operator saw. There are no matching
issued Sturgeon temperature forecasts here. Do not score a model win.

Use the fixed starts, histories, source filters, hourly targets and qualifying
years in [coverage.json](coverage.json). Compare both assumed reporting delays
of two and six hours. Only the 2016–21 paired years may inform calendar or
model coefficients. Hold 2022–26 out from fitting. Several of these seasons
were used for other Longview tests. Test both seasons separately.

1. At each station calculate the earlier mean for each UTC hour of the
   season. Average the same hour over the seven days centred on that date
   within each reference season, then across years. Require at least three
   values per year and four years per hour. Omit unsupported starts.
2. Compare holding the last local observation, the local calendar, and
   adding the last 72 hours' mean Longview departure from that calendar,
   decaying with a 14 day time constant from the last reading.
3. Fit two nested linear models at each delay, season and lead day. Use
   daily 03 UTC starts within the same date limits in 2016–21, requiring
   the same inputs and all 14 supported days as in the coverage check.
   Require at least 60 starts for fitting across at least four years.
   Regress the mean observed Longview departure in that 24-hour lead day on
   the preceding 24 hours' mean local departure at cutoff and the difference
   between that and the preceding 48 hours' mean. Add the same two features
   at Dodson in the upstream model. Use least squares with a fixed penalty
   of 10 times the sum of squared slopes in Celsius units. Leave the
   intercept free. Add that day's prediction to the hourly Longview calendar.
4. Use identical hours within each comparison. Report signed errors
   (forecast minus observed), middle 80% of historical errors, RMSE in °C,
   the counts on each side of 18 and 20.5 °C, per-start spread and distinct
   measured hours by lead. Overlapping starts are dependent. No inference
   about individual fish, catches or calibrated prediction intervals.

Require six retained starts per qualifying year and delay. To advance the
upstream model to an independent check, require at least 5% less RMSE than
each of local regression, decaying memory and holding in each of days 1–3,
4–7 and 8–14 in both seasons and delays. Also require no greater than 5%
increase over local regression in any single lead day pooled within season
and delay, and lower error than local regression in a majority of eligible
years in every band. Report all failures. Close a failed test without tuning
on the evaluation years. A win would require new prospective testing before
any change to the live forecast.
