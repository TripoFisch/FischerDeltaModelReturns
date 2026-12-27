# Does the right season depend on where the survey samples?

Registered December 27, 2026 UTC on 714714e4ad1587cd01b1d2a3422587ff30f2db25.
The [station check](spatial.md) found a wide Bay Study footprint and
a concentration near the Suisun Bay boundary in the other program.
Check the chance a **survey sample** includes at least one recorded
striped bass of 457 mm or longer. The current monthly fishing factors
were fitted to the wider archive including evaluation years. They are
relative scores. Refitting from the older years only permits a comparison
of ideas, without treating the shipped factors as independent probabilities.

## Frozen comparison

Use only the two [eligible Bay groups](inventory.json) with the original
exclusions. Predict separately for each survey and method. No pooling
of outcomes from distinct surveys in the score. Cover the full dates
2006–15 and 2016–25 separately. Fit once on the 1980–2004 part of
development. Leave 2005 as a buffer. This assumes the old survey samples
were available within 180 days. The data were later integrated and
possibly revised. No issued forecast, observation latency record or
matched competitor is available. The test is historical and conditional
on sampling, with the target date, reach, survey and gear known. No
future sampling plans or water readings enter the estimates.

For each gear in each survey use its constant rate (positive samples
plus 0.5 divided by samples plus 1). For the **shared calendar** control
use relative monthly rates across both Bay groups and all their gears
combined. For the **local calendar** trial instead use the rates of this
specific survey and gear. For either curve add the equivalent of one
average month's samples at the corresponding constant rate to each
month's actual counts, counting successes proportionally. Rescale each
curve to match that gear's constant rate averaged over its historical
sample months. No tuning. An unseen gear is unsupported. Score all
eligible samples together and show the methods separately.

The same date has one calendar estimate at every lead from 1 to 14
days. Count a sample only once. As a separate diagnostic for leads
1, 3, 7 and 14 days hold the last known sample-day detection rate at
the same station with the same survey and gear, through the issue date
minus 180 days. Require an observation no older than two years (730
days) at issue. Report paired support, age and squared errors separately.
No imputation and no assumption of real-time survey access.

## Decision

Use the Brier score (mean squared probability error) and mean negative
log likelihood in natural units. Lower is closer. Report predicted
and measured positives, ability to rank positives above negatives
(AUC with half credit for ties), the spread of yearly errors and
sensitivity to leaving out one year at a time. Report measured and
expected monthly counts. Rerun excluding any positive sample with a
fractional large-fish count in training and evaluation. This is a
stress test only. Whole numbers too can be expanded estimates.

Require at least 95% of eligible samples scored per survey and period and
at least 20 positives on 15 dates. Require lower Brier and log loss than
both controls in each survey and period, no log loss regression in any
leave-one-year-out or fractional sensitivity comparison, and total
predicted positives within 25% of actual. Do not hide a loss in the
larger survey. A pass motivates an independent test. No deployment or
prediction of sport catch.
