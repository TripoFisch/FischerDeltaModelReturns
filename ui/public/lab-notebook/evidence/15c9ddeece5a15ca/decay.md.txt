# Does local heat memory help a two-week forecast around the harbor?

27 December 2026 UTC on `2c413af12eb527d4f11546e4c291d5fca22b6455`, after the
[three-station comparison](protocol.md) and before computing forecast
errors. A thermometer cannot stand in for all three. Test local daily
temperatures as a possible habitat input. This is an offline replay.
Later archives may revise the readings. No fish records, no 2026
outcomes, no production changes and no claim of issued skill.

Freeze an independent seasonal average at each station. Use 2010–19
only. Give each year equal weight. Average daily means in a ±7 day
calendar window within that year's record, allowing year-end wrap
and treating leap day as February 28. Require at least seven dates in
a year and at least six years. Each daily mean requires 20 clear hours.
Estimate how much of a local temperature anomaly survives separately
for each station, season of the first target date and lead from day 1
to 14. Use every earlier daily start from January 5 through December 16
inclusive. Fit a zero-intercept slope from the mean anomaly over the
last 72 hours at cutoff to the target daily anomaly, with slope limited
to [0,1] to model decay. For hourly departures use the calendar daily
mean for that UTC date. Require at least 100 earlier pairs in each
fit from at least five years. Freeze coefficients before testing.

Use 23 UTC origins on January 5 then every seven days through December
16, 2021–25. Check independent assumed thermometer delays of two and
six hours. Inputs end at the cutoff. Require 58 recent hours of 72,
19 of the last 24 and the latest observation within two hours of
cutoff. Use exactly the same next 14 full UTC dates for all methods.
Require at least 20 measured hours in each target day. Disclose any
incomplete starts. Compare holding the last observed hour, the
seasonal average, a 14-day exponential decay of the anomaly to noon
of the target day, and the fitted decay. Score all 14 days separately,
days 1–3, 4–7 and 8–14, and by evaluation year and season. Give RMSE,
bias, 10th and 90th percentiles of errors, distinct dates, number of
daily striped bass temperature factors predicted incorrectly and
annual replication. Overlapping starts are dependent.

Require at least three years per station, season and delay with six
full starts each. To advance a method over holding require 5% lower
RMSE in each lead band for each station and delay, no individual
lead or season over 5% worse, and no increase in wrong categories
per band. For fitted decay require the same comparisons against
fixed decay. Also require lower error in a majority of represented
years in each band. Report any failures. Even passing supports
prospective testing only. External comparisons require verified
issued temperatures for the same sites and times. No coverage
points or competitor ranking in this experiment.
