# Can a clock-insensitive oscillation obey the same gain limit everywhere?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/river-mouth-sign-20261229.html) · Bay-Delta water pathways · 2026-12-29 · completed

Taking only the common sign and size of the delayed correction did not remove the early stress.

## Question

The two- and one-day turn-ons each retained a delayed-reading loss. A late tide may move an instrument forecast through a turning point where the sign is intrinsically uncertain.

## Method

Use the same forecast-only oscillation under a known earlier timestamp and after censoring the latest report. Apply only the signed common increment across the two resulting vectors, without access to any later report. Test an unaligned earlier time, a true delay with time retained and a two-lunar-day delay for the end of the entry correction. Include no-wait and sign-inverted controls. Show every launch and lead on the previous masks.

## Measured

Use the existing six-case screen. Require finite nonnegative salt and relative transport residual under 1e-6. At least 24 matched readings per station and window. No loss above 5% in any of seven conductivity windows. Do not reduce wins over holding the last value overall or among excluded gauges. Average and median relative RMSE must not worsen overall or in week two. Check DSM2 QUAL on the three common dates at the seven nominal locations and five better matched ones, full duration and first five days. Do not recommend a physical change at the expense of any full-period win count. No hydraulic changes allowed in a salt-only trial. Follow favorable comparisons with an independent check and stress on starting data. No automatic live activation. The 17 recovered November sites and both mapped locations of two extra marsh sites are additional vetoes. Report any entry exceeding 5%.

## Results

The earlier, clock-aligned and common increment treatments gave 423.30, 423.24 and 423.30 µS/cm. None worsened a nominal record beyond 5%. Their worst stress was about 8.5–8.6%.

Combining the common correction with a two-lunar-day rise gave 423.71 and a 5.5% maximum stress. Reversing the common change raised the average to 437.87.

The first execution assumed 1,344 samples. The November file ends at 1,328. Each forecast is now built to the length of its actual clock and the existing prediction identity is checked.

## Physics

Signed agreement retains the common contribution even when both calculations miss the same phase.

## Prediction

The timing perturbations do not explain every error. A common timing sign at the meter does not guarantee the turning point was right.

## Decision

Reject the sign-only protection. Use the separate nonoverlap test for the working comparator.

## Limitations

Repeated development replays with historical forcing. DSM2 QUAL covers only three shared dates. Five better aligned locations and a wider set of seven are shown separately. The two additional marsh gauges carry no direct DSM2 result here. Public forecast skill remains untested.

Repeated development replays with historical forcing. DSM2 QUAL covers only three shared dates. Five better aligned locations and a wider set of seven are shown separately. The two additional marsh gauges carry no direct DSM2 result here. Public forecast skill remains untested. The six 2026 dates are known development records. The September 18 transfer is not pooled. Comparisons of point forecasts and historical hydraulic hindcasts describe matched errors, not equal information at issue.

## Reproduction

Use the study guide and pinned inputs. Preserve the case clocks, station exclusions and earlier controls. Recreate intermediate arrays in separate private scratch.

## Record history

- 2026-12-29 · Registered the method and acceptance tests before looking at its results.
- 2026-12-29 · Recorded the results and the decision. No deployed settings changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/river-mouth-sign-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/river-mouth-sign-20261229.json)
