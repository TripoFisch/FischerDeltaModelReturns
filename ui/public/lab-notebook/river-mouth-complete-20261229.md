# Will a fully consistent warmup preserve the September transfer?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/river-mouth-complete-20261229.html) · Bay-Delta water pathways · 2026-12-29 · completed

Recomputing the warmup and the entire September release with the same salt transport improved error slightly. It still trailed holding the last reading.

## Question

The initial September application used a different method on the earlier week. Recreate the whole sequence on the same water before relying on it.

## Method

Use the separately verified September 18 clock. Restore the original seven-day computation and two-thirds alternative from the locally generated, hash-verified earlier state. Rebuild the same weekly and half-tide adjustment and compare against the no-rebuild control. Score only after verifying original forecast and operator identities. Follow the point screen, full withheld version and day-14 denominator. Check both additional arms and 25-hour diagnostics. Do not select alternative timings or remove stations.

## Measured

Use the existing six-case screen. Require finite nonnegative salt and relative transport residual under 1e-6. At least 24 matched readings per station and window. No loss above 5% in any of seven conductivity windows. Do not reduce wins over holding the last value overall or among excluded gauges. Average and median relative RMSE must not worsen overall or in week two. Check DSM2 QUAL on the three common dates at the seven nominal locations and five better matched ones, full duration and first five days. Do not recommend a physical change at the expense of any full-period win count. No hydraulic changes allowed in a salt-only trial. Follow favorable comparisons with an independent check and stress on starting data. No automatic live activation. The 17 recovered November sites and both mapped locations of two extra marsh sites are additional vetoes. Report any entry exceeding 5%.

## Results

The original averaged 493.88 µS/cm on 42 sites and the explicit reference 491.21. The two-thirds transport change for the forecast alone gave 490.22. Extending it through the seven-day warmup gave 489.51, improving 36 sites against the original. Both additional marsh sites improved at nominal locations.

The delayed ramp at the sensor reduced error to 483.56 and improved 40 sites. Returning the reserved sites to the hydraulic trace gave 486.26 and improved 39. Maximum ramp loss across the reported windows was 3.28%.

Both ramp options beat holding in only 11 of 42 pairs. Holding averaged 451.90. The earlier water-state identity and the original forecast were verified before scoring.

## Physics

A consistent transport clock removes a mismatch between initialization and prediction. Most error remained after that correction. A sensor adjustment is a separate readout.

## Prediction

The extra start supported a modest physical gain. A distinct persistence deficit remains even with local history.

## Decision

Keep this as a consistency test. Do not use this date to tune the ramp or combine it with the three shared DSM2 dates.

## Limitations

This September date is separate from the original six. Historical boundary information and the initial gauge estimates differ from an issued forecast. This start has no paired DSM2 result.

Repeated development replays with historical forcing. DSM2 QUAL covers only three shared dates. Five better aligned locations and a wider set of seven are shown separately. The two additional marsh gauges carry no direct DSM2 result here. Public forecast skill remains untested. The six 2026 dates are known development records. The September 18 transfer is not pooled. Comparisons of point forecasts and historical hydraulic hindcasts describe matched errors, not equal information at issue.

## Reproduction

Use the study guide and pinned inputs. Preserve the case clocks, station exclusions and earlier controls. Recreate intermediate arrays in separate private scratch.

## Record history

- 2026-12-29 · Registered the method and acceptance tests before looking at its results.
- 2026-12-29 · Recorded the results and the decision. No deployed settings changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/river-mouth-complete-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/river-mouth-complete-20261229.json)
