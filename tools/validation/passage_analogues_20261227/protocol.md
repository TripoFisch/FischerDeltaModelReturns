# Can earlier runs with a similar latest week predict when fish will pass?

Registered December 27 UTC at `c0992092dba56e9cf40cfc0ba4414fa82eaa43da`.
The existing [Bonneville replay](../bonneville_20261227/README.md)
and [Ballard replay](../ballard_passage_20261227/README.md) gave mixed
results when we changed the size of a typical run using recent counts.
That adjustment keeps the same timing even in a year when a run
starts early. Try one common rule that can also change the shape.
Select no parameters on the results. These are previously studied
years. No new holdout is being opened.

## Fish and clocks

Use only the archived DART daily Bonneville adult Chinook files for
2005–25 with matching source digests, April–May and August 1–November
15 separately. Preserve all quality exclusions and at least eight
complete years among the prior ten. Use the original 2015–19 and
2020–25 test groups separately. Use only the nine previously accepted
estimates of sockeye passage at the Ballard Locks, June 12–July 31.
Keep training fixed to 2010–14, testing 2015 and 2017–19. No mixing
of rivers, species or seasonal windows. Do not access 2026 passage
counts, later Ballard chart years or any future targets. Use only
archived summaries for external reports. Do not redistribute raw
DART counts.

For every start predict 14 local dates beginning with the issue
date. Assume the latest reading is either three or seven dates
before the start. Repeat both delays on the same starts. At
Bonneville allow all starts with a full week of inputs at both
delays and a full fortnight of targets, starting at zero-based day
13. This costs four starts per season relative to the earlier study.
At Ballard use all 16 previously registered starts. Supply the
forecast routine only the prior years and counts through the assumed
reporting cutoff. Do not use any current seasonal total or later
observations in prediction. Current records may contain revisions.
These are historical diagnostics at assumed delays, not previously
issued forecasts. The original selection of complete seasons used
retrospective quality checks. No verified matching daily competitor
at these gauges was found in the earlier screens. Score holding the
last count separately. Neither a passage count nor its error is
evidence of angler success.

## One candidate

For the seven local days ending at the cutoff, take the mean count
over all seven and the change between the first and last three
days. Represent the level as log2(1 + mean) and change as the last
three-day log level minus the first three-day log level. One log
unit is a doubling after allowing for zeroes. Compare with each
prior run over the same dates. Give each run weight proportional
to 1 / (1 + squared level difference + squared change difference).
These weights are fixed for the fortnight. Apply them to each past
run's daily profile smoothed as in its original local study (seven
days for Bonneville, five for Ballard, truncated at boundaries).
This keeps predictions nonnegative without knowledge of the final
run size. No rescaling, arrival-date fitting, extra adjustment,
weather retrieval or species parameters.

Compare the weighted profile with that same profile using equal
weights, the original local calendar, the earlier recent-week rule
and the last reading held constant. Retain the scaled Sturgeon
month weights for Bonneville as a seasonal reference. For Bonneville
at seven days of delay end the earlier rule's comparison week at
that same delayed cutoff, preserving the original regularization
and forecast decay. Verify against the original rule at three days
and check both Ballard controls. No selecting the winning delay,
method or window after evaluation.

## Acceptance

Count distinct target dates and overlapping starts. Report RMSE and
mean absolute error, bias and the middle 80% of signed errors in
fish per day by lead 1–14 and for days 1–3, 4–7 and 8–14. Use
linearly interpolated empirical quantiles. Report total-count mean
absolute error over the fortnight and errors by year. Retain failures.
Use the original equal-year mean of annual RMSE at Bonneville and
pooled errors at Ballard. The summaries cannot be treated as
independent trials or future confidence intervals.

Keep the earlier acceptance rules at each site, now on the matched
starts. At Bonneville require four years per group, 5% improvement
against the raw calendar and holding in days 1–3 and 8–14 and no
lead more than 10% worse than calendar. At Ballard require at least
5% improvement against the calendar and holding in each band and
in total-count MAE, week two better than each in at least three
years and never more than 10% worse. Also require 5% lower week-two
RMSE than both equal weights and the earlier recent-week rule at
each site, run and period. Both delays must pass. A pass justifies
seeking new independent data only. No changes to fishing settings,
published forecasts, protected species or maps.
