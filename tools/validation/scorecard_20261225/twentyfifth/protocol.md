# Middle River and Rush Ranch · decision rules

Change salt transport or the initial salt inventory only. Run Sturgeon on
the same archived hydraulics, gates, source concentrations and five-minute
time steps as the [previous trial](../twentyfourth/). Keep the full-network
water digest identical. Test each area on its own, including the actual
deployed Rush Ranch initialization in the baseline and in the South test.
Use the same archived DSM2 channel means. No observation from Middle
River, Bacon Island or Second Mallard may drive a prediction. Old River at
Highway 4, Victoria Canal and USGS First Mallard are the only possible
inputs, using the original pre-publication snapshots with the same
coverage and plausibility checks. Never change a gauge prediction directly.

## Time and coverage

* Develop on December 5–10, 2026. Save the selection before scoring later
  issues. The primary comparison repeats the first matched regional start
  on December 11–14 and 20–25 with the same two water archives. These
  observations appeared in earlier studies. They test a frozen change on
  different dates from development but cannot establish future skill.
* Include all available paired hours 6 through 23, 24 through 47 and
  48 through 119 as in the previous replay. Match a reading within
  30 minutes and require both it and the target to follow both actual
  publication times. Recheck using hours since the later publication,
  and report holding the last reading. Show the two time blocks apart.
* Also use the last common issue each day with a full short forecast
  window in the frozen archive, distinct from the primary issue. This
  checks other tidal phases. Windows can overlap, so keep this separate.
* Use root mean square error (RMSE), pooled by matched row within each
  group and unit. Report Middle River's typical range as the median of
  the within-forecast maximum minus minimum, with complete or nearly
  complete short windows (at least 15 matched readings). Also compute
  RMSE after subtracting each window's own mean from predicted and
  measured series. This penalizes a larger swing at the wrong time.

## Independent decisions

* South Delta needs a lower short-window conductivity RMSE than DSM2
  and current Sturgeon, pooled at the four previous sites. Keep the
  previous 5% limit against each comparator at each gauge. Improve
  the two independent gauges as a group. At Middle River reduce both
  the typical range shortfall and the mean-removed RMSE against
  current Sturgeon. Require the pooled improvement to survive the
  change of publication clock and the other start times.
* Rush Ranch needs at least 10% lower pooled salinity RMSE at hours
  48 through 119 than both current Sturgeon and DSM2. Improve both
  gauges including Second Mallard independently. Keep the short and
  second-day pooled errors within 5% of current Sturgeon. Check for
  a reversal of the long-lead gain on either time block, after actual
  publication and on the other starts.
* Block a change for more than 5% harm to any other measured
  conductivity site against current Sturgeon across hours 6 through 119
  or for material harm in a particular period. Include Hunter Cut and
  Grizzly Bay as extra downstream checks wherever readings are available.
  Flag every short-window loss over 5% separately.
* Count all initial increments in EC times volume. Keep the raw budget
  and independently tally the signed residual flow at zero-volume nodes.
  Require unexplained error below 1e-8 of starting inventory, positive
  finite concentrations, unchanged hydraulics and all primary gauges.
  Withhold a failed combination. A second attempt needs new evidence.
