# Can the marsh gain be separated from the 35-site update?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-cloud-attribution-20261229.html) · Bay-Delta water pathways · 2026-12-29 · completed

The marsh contribution and the point inversion solve different parts of the problem. Cygnus supplies most of the local signal.

## Question

The weekly correction is applied after a much wider change. Is it the combination or the inventory around two local sites that matters?

## Method

Keep the weekly signal and bleed to the 43 ground points fixed. Remove the wider point inverse, or isolate each of the two western sensors, with the launch weight correctly adjusted. Compare both the incremental effect of a marsh intervention and the marginal effect of the standard inversion. Repeat the known six dates on the broader screen and report whether the separate September result agrees. This is an ablation, with no tuning on September outcomes.

## Measured

Use the existing six-case screen. Require finite nonnegative salt and relative transport residual under 1e-6. At least 24 matched readings per station and window. No loss above 5% in any of seven conductivity windows. Do not reduce wins over holding the last value overall or among excluded gauges. Average and median relative RMSE must not worsen overall or in week two. Check DSM2 QUAL on the three common dates at the seven nominal locations and five better matched ones, full duration and first five days. Do not recommend a physical change at the expense of any full-period win count. No hydraulic changes allowed in a salt-only trial. Follow favorable comparisons with an independent check and stress on starting data. No automatic live activation. The 17 recovered November sites and both mapped locations of two extra marsh sites are additional vetoes. Report any entry exceeding 5%.

## Results

Across the six earlier starts the two local terms alone yield 3,240.12 µS/cm at the extra sites. Adding the broader inversion changes this to 3,240.83. With only the Cygnus term it is 3,281.85. With only Sunrise it is 3,887.63. The Cygnus-only correction also has failures at shorter leads.

On the additional date the local-only and full versions at Cygnus give 5,600.08 and 5,599.20. Removing Cygnus from the full version increases that to 7,900.22. At Sunrise the corresponding two-term values are 3,609.50 and 3,608.79.

Without the earlier point analysis the 233 ordinary-site mean improves by only 0.051 on the six cases. Average relative week-two error increases slightly and the matched DSM2 comparison stays at ten wins out of fifteen. The combined result has twelve wins.

## Physics

The Cygnus record reaches water beyond its own observation point. That influence alone does not justify removing the second record.

## Prediction

Individual successes at the two added gauges do not establish broader skill and can hide a weaker week two.

## Decision

Keep both stations and the broader point term as distinct contributions. Reject the single-site substitutions.

## Limitations

The test uses one additional historical launch. Scores are station RMS errors in µS/cm. Future external conditions are reconstructed. There is no prospective forecast, unobserved year or direct DSM2 QUAL match on this date.

The September 18 verification interval is separate from the original six scored intervals. Published earlier model results exist. Its initialization overlaps the September 3 verification period. This tests transfer to a different launch. It is neither a prospective test nor a new independent validation year. All other holdouts remain closed.

## Reproduction

Use the study guide and pinned inputs. Preserve the case clocks, station exclusions and earlier controls. Recreate intermediate arrays in separate private scratch.

## Record history

- 2026-12-29 · Registered the method and acceptance tests before looking at its results.
- 2026-12-29 · Recorded the results and the decision. No deployed settings changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-cloud-attribution-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-cloud-attribution-20261229.json)
