# Can a station tell when to diverge from the network forecast?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/river-mouth-predictability-20261229.html) · Bay-Delta water pathways · 2026-12-29 · completed

Prelaunch reliability helped the simple half blend but could not remove its large local increases.

## Question

A large difference between yesterday and forecast day 14 can mean the model loses salt or a real front will arrive. Test whether forecastability in the preceding week helps distinguish these cases.

## Method

Use the independently frozen rehearsal weights, prior noise-to-signal and the previous fortnight range to shrink the half blend. Compare fixed convex weights, implicit clipping by scaled disagreement, inverse performance, a two-tide decay and a slow return to the physical trend. Include every station and instrument-only misses on the actual common mask.

## Measured

Use the existing six-case screen. Require finite nonnegative salt and relative transport residual under 1e-6. At least 24 matched readings per station and window. No loss above 5% in any of seven conductivity windows. Do not reduce wins over holding the last value overall or among excluded gauges. Average and median relative RMSE must not worsen overall or in week two. Check DSM2 QUAL on the three common dates at the seven nominal locations and five better matched ones, full duration and first five days. Do not recommend a physical change at the expense of any full-period win count. No hydraulic changes allowed in a salt-only trial. Follow favorable comparisons with an independent check and stress on starting data. No automatic live activation. The 17 recovered November sites and both mapped locations of two extra marsh sites are additional vetoes. Report any entry exceeding 5%.

## Results

A rehearsal-weighted forecast gave 370.81 µS/cm and 129 wins against 231 held readings with 21 full-period violations. The inverse rehearsal gave 392.90 and 24 violations.

The amplitude-based weighting gave 388.16, with 11 violations and 20 wider QUAL wins. A smaller fixed change gave 395.31 and 14 violations.

Fading the blend within two semidiurnal tides gave 421.52 and no full-period violations. A shorter lead still worsened by up to 15.8%.

## Physics

An earlier demonstration of repeatability does not identify an unexpected change in the supply of water.

## Prediction

Some candidate choices are materially better than holding at more sites. None satisfies the local screen.

## Decision

Reject large changes to the entire signal. Test a weight on the oscillating part only.

## Limitations

Repeated development replays with historical forcing. DSM2 QUAL covers only three shared dates. Five better aligned locations and a wider set of seven are shown separately. The two additional marsh gauges carry no direct DSM2 result here. Public forecast skill remains untested.

Repeated development replays with historical forcing. DSM2 QUAL covers only three shared dates. Five better aligned locations and a wider set of seven are shown separately. The two additional marsh gauges carry no direct DSM2 result here. Public forecast skill remains untested. The six 2026 dates are known development records. The September 18 transfer is not pooled. Comparisons of point forecasts and historical hydraulic hindcasts describe matched errors, not equal information at issue.

## Reproduction

Use the study guide and pinned inputs. Preserve the case clocks, station exclusions and earlier controls. Recreate intermediate arrays in separate private scratch.

## Record history

- 2026-12-29 · Registered the method and acceptance tests before looking at its results.
- 2026-12-29 · Recorded the results and the decision. No deployed settings changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/river-mouth-predictability-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/river-mouth-predictability-20261229.json)
