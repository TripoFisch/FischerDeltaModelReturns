# Bonneville adult Chinook · December 27, 2026 UTC

Registered against Sturgeon 2.1.1 at 65b30af961d2510f8bf8a4ffc2d13bc20105bfaf.
Compare the seasonal shape used in [Columbia fishing](../../../regions/columbia/fishing.toml)
with measured passage timing at a single location. Look separately at
whether daily passage at this location could be forecast a fortnight ahead.
This is historical work. No issue-time archive of count revisions is
assumed. No operational change may follow this screen alone.

## Field evidence and boundaries

Use the [Columbia Basin Research daily count archive](https://www.cbr.washington.edu/dart/query/adult_daily),
US Army Corps of Engineers, Bonneville Dam (BON), total adult Chinook.
Exclude jacks, species totals, clipped-only counts, and estimated effort.
Use the [provider's calendar](https://www.cbr.washington.edu/dart/metadata/adult)
for spring (March 15–May 31) and fall (August 1–November 15), inclusive
in the local project dates. These are timing groups. They cannot identify
an individual fish's run, catchability, spawning area or arrival at the
river mouth. Do not use these counts as Buoy 10 catch or Willamette fish.
Record the original query, hash and retrieval date. Retain only summaries
in the repository. No restricted fish or angler records.

Select years 2005–2025. Missing days, nonnumeric counts, duplicate days
or negative counts invalidate that season. A true zero is valid. Require
a positive total. Before the target year, use only complete seasons
within the prior ten years, with eight or more available. Test on 2015–19
and 2020–25 separately. Freeze both methods for both groups before fitting.
The second group is the chronological check. There is no tuning step.
No horizon shortening for failures.

## Run timing

Compare the spring and fall monthly season weights from the release with
a flat season and the preceding ten years' calendar mean of counts. Normalize
each curve to sum to one over its own run. Compare the median passage
date (first day the cumulative share reaches 50%), 10th and 90th percentile
dates, and mean absolute difference of cumulative shares over days. Also
test a single smoother. Replace each calendar mean with its seven-day
centered mean, truncated and renormalized at the ends. Only prior years
contribute. Report one row per season per year. Give each year equal weight.
The seasonal multiplier is a habitat input. The timing comparison evaluates
its shape alone. It cannot establish lower-river suitability.

## Daily counts

Make a historical prediction before each day in each run with a complete
14-day target block and at least nine prior days of this run. The latest
permitted input is the count three calendar days before day 1. Use seven
days ending there. This is a conservative delay assumption, not proof that
these exact data were published then. Revised end-of-season data cannot be
used to claim prospective performance. Benchmark the last available count
held steady, the preceding ten-year mean for each date, and the seven-day
smoothed curve. One new candidate adjusts the smooth curve using the
recent sum of seven counts divided by the sum expected for those dates.
Shrink that ratio toward one by adding one week's average historical
passage (over the run) to numerator and denominator. Apply the adjustment
to each predicted day, decreasing its impact by exp(−(lead−1)/14).
A second control scales the release's seasonal curve to the mean prior
run total. Never use the current year's final count in a prediction.

Report RMSE, mean absolute error, 10th and 90th percentiles of signed
error by day (1–14) and average RMSE over years. Preserve early and late
season differences. Show the fraction of years improved against each
control. Require at least four seasons in each evaluation group for each
run. Advance a method only to a new prospective test if, in each run and
group, it improves on the unadjusted calendar mean and last reading by
at least 5% on average yearly RMSE in both days 1–3 and 8–14, without
more than 10% deterioration against calendar on any lead. Keep all adverse
outcomes. No competing issued predictions are identified for this test.
A calendar reconstructed from the provider's definition remains a baseline.
Do not attribute it to a forecasting service.
