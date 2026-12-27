# Did an earlier harbor temperature signal help predict striped bass encounters?

Register December 27, 2026 UTC on `11c863166e44e9f8962b2b91627f192134bc7b5d`. The
[calendar study](../hudson_bass_20261227/README.md) already established
the large change in the reported encounter rate. The [three-station
study](../harbor_heat_20261227/README.md) established spatial
differences. Neither checked whether a regional temperature signal
available before fishing helps the calendar. This is a retrospective
test of that question. The earlier results and broad seasonal misses
are known. No production change, fishing advice or 2026 fish records.

## What is measured

Use exactly the [individual boat sample](../hudson_bass_20261227/boats.md),
excluding 2020. Require the totals to match the archived month and
year counts before analysis. Use one binary outcome per eligible
angler trip, one or more striped bass versus none. Process interviews
in memory and publish only aggregates. Make no assumptions about
where in the estuary anyone fished. Never attach a point measurement
to an individual angler or treat the dock as the fishing location.
The predictor describes the wider harbor on a date, independent of
any interview. Prepare it for all dates before matching to grouped
daily trip and encounter counts.

Use the earlier [hourly heat archive](../harbor_heat_20261227/stations.json)
at the Battery, Bergen and Sandy Hook. Define a common origin at
04 UTC, on or before New York midnight. For target local date D
and day L from 1 to 14, use the origin on D minus (L−1) calendar days.
These are local day labels, not precise trip lead hours. Require at
least 20 clear hours in the 24 hours ending two hours before origin.
Repeat with six hours' delay. No later water readings, no estimates
of conditions at the fishing location and no future sampling effects.
Historical archives may contain later edits. These are simulated
cutoffs with unknown actual latency.

Apply the [existing temperature bands](../../../regions/ny-harbor/fishing.toml)
to each eligible station mean. Require at least two stations. Take
the mean of their scores with equal weights, holding that regional
signal throughout the forecast. Record station availability and
disagreement. Require the whole set of 14 origins and both delays
for a date to enter the comparison. Report omissions rather than
substituting monthly heat. No individual local prediction may be
inferred from this regional diagnostic.

## Controls and stop rules

Use 2014–19 only to fit a flat earlier encounter rate, the existing
month weights, and those same weights multiplied by the regional
temperature signal. Use the same eligible dates for every method.
For each method, lead and delay scale the weights to match the
training trip rate exactly, capping probabilities at one. Freeze
before scoring 2021–25. Use no fitted response to temperature or
adjustment for the known later increase. No contemporaneous last
trip or other agency probability forecast can be verified here.
Both comparisons are N/A. The flat control uses earlier years.

Require 60% of registered trips in each period, at least four earlier
and three later years with 20 eligible trips each, and at least
20 trips over ten dates with a regional score below one in each
period for every lead and delay. If support fails, report the
coverage and stop without ranking. Otherwise show Brier score
(mean squared probability error), observed and expected encounters,
bias and middle 80% of signed daily rate errors. Report by lead,
by year and across days 1–3, 4–7 and 8–14. Repeat Brier scores with
equal weight per fishing date to check clustering. Do not treat
different leads, anglers in one party or repeated dates as
independent replication.

Require the temperature adjustment to lower Brier score by 2% or
more against both controls in every lead band, weighting and delay.
No individual lead may worsen by over 2%. Require lower error in
at least three later years per band, and no increase in absolute
overall bias. A pass would justify a new prospective check only.
A failure does not show that temperature has no role in fish behavior.
