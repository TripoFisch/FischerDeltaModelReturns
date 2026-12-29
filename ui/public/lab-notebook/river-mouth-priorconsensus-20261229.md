# Can a forecast benefit from a water estimate only when tide and meter agree?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/river-mouth-priorconsensus-20261229.html) · Bay-Delta water pathways · 2026-12-29 · completed

The largest mean improvement came with too much local damage.

## Question

Forcing the same answer at every point would hide when two methods disagree and neither should command the forecast. Determine whether an explicit reliability limit is more useful.

## Method

Test fixed one-half and three-quarter weight on the four-component local forecast versus the unaltered one-tide estimate. Also test a natural shrinkage based on the discrepancy versus the prior week spread, an agreement-only branch, a trimmed median and an equal-weight average that separately includes holding. Contrast a scale-inverted weight. Keep the conditional forcing caveat.

## Measured

Use the existing six-case screen. Require finite nonnegative salt and relative transport residual under 1e-6. At least 24 matched readings per station and window. No loss above 5% in any of seven conductivity windows. Do not reduce wins over holding the last value overall or among excluded gauges. Average and median relative RMSE must not worsen overall or in week two. Check DSM2 QUAL on the three common dates at the seven nominal locations and five better matched ones, full duration and first five days. Do not recommend a physical change at the expense of any full-period win count. No hydraulic changes allowed in a salt-only trial. Follow favorable comparisons with an independent check and stress on starting data. No automatic live activation. The 17 recovered November sites and both mapped locations of two extra marsh sites are additional vetoes. Report any entry exceeding 5%.

## Results

A half blend gave 344.82 µS/cm versus 433.93. It won 141 of 231 against holding. There were 38 full-period increases over 5%. Day 14 gave 347.51 against 434.73 with 61 losses over the limit.

The half blend won 12 of 15 and 18 of 21 against QUAL, averaging 493.4 versus 616.2 and 621.2 versus 859.4 respectively. Three-quarters on the meter gave 370.27 and 54 local violations.

A three-way median won 163 of 231 against holding but breached 63 local tests. Using the discrepancy to shrink toward the simulation still left 27.

## Physics

Weighting a local historical estimate regularizes some large offsets. It can discard a real incoming pulse or the correct hydraulic phase.

## Prediction

The mean is favorable to a blend and the local evidence rejects universal use.

## Decision

Reject the blend as a general prediction rule. Separate tide from background and test earlier predictability.

## Limitations

Repeated development replays with historical forcing. DSM2 QUAL covers only three shared dates. Five better aligned locations and a wider set of seven are shown separately. The two additional marsh gauges carry no direct DSM2 result here. Public forecast skill remains untested.

Repeated development replays with historical forcing. DSM2 QUAL covers only three shared dates. Five better aligned locations and a wider set of seven are shown separately. The two additional marsh gauges carry no direct DSM2 result here. Public forecast skill remains untested. The six 2026 dates are known development records. The September 18 transfer is not pooled. Comparisons of point forecasts and historical hydraulic hindcasts describe matched errors, not equal information at issue.

## Reproduction

Use the study guide and pinned inputs. Preserve the case clocks, station exclusions and earlier controls. Recreate intermediate arrays in separate private scratch.

## Record history

- 2026-12-29 · Registered the method and acceptance tests before looking at its results.
- 2026-12-29 · Recorded the results and the decision. No deployed settings changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/river-mouth-priorconsensus-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/river-mouth-priorconsensus-20261229.json)
