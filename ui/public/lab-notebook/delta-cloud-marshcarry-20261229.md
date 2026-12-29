# Do robust moving markers preserve the seven-day benefit at the two marsh gauges?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-cloud-marshcarry-20261229.html) · Bay-Delta water pathways · 2026-12-29 · completed

Combining a moving salt estimate with a full week of local history improved 208 of 233 station periods.

## Question

The point inverse and the chronological tracer can correct some of the same locations twice. A one-tide median stripped of the unresolved swing may be less fragile.

## Method

Take the previously fixed moving median, the reversed attribution, and the earlier proportional observation inversion separately. Add only the uncovered part of the seven-day local-only signal. Check both orders and their symmetric average. Include exact no-signal identities. Keep the ordinary, blind and western alternatives on the same clocks.

## Measured

Use the existing six-case screen. Require finite nonnegative salt and relative transport residual under 1e-6. At least 24 matched readings per station and window. No loss above 5% in any of seven conductivity windows. Do not reduce wins over holding the last value overall or among excluded gauges. Average and median relative RMSE must not worsen overall or in week two. Check DSM2 QUAL on the three common dates at the seven nominal locations and five better matched ones, full duration and first five days. Do not recommend a physical change at the expense of any full-period win count. No hydraulic changes allowed in a salt-only trial. Follow favorable comparisons with an independent check and stress on starting data. No automatic live activation. The 17 recovered November sites and both mapped locations of two extra marsh sites are additional vetoes. Report any entry exceeding 5%.

## Results

Mean error fell from 433.93 to 432.86 µS/cm. The inverse and proportional alternatives gave 432.92 and 432.93. Reversing the order changed less than 0.001 in each six-launch average.

At the two additional western gauges the moving median reduced error from 4,030.96 to 3,240.64 on 12 pairs. Holding still scored 2,642.14. The new estimate beat that simpler forecast on five pairs.

Twelve of 15 strict and 16 of 21 wider comparisons beat DSM2. Only 97 of 231 beat persistence, one more than before.

## Physics

The allocation gives the weekly signal only the share not already estimated by the earlier trajectory. The measurements change the salt inventory at the start, with explicit accounting.

## Prediction

The core mean is stable but the launch-to-launch differences remain large compared with the gain.

## Decision

Retain the moving estimate for further controlled tests, including the independent launch and gauge disturbances.

## Limitations

Repeated development replays with historical forcing. DSM2 QUAL covers only three shared dates. Five better aligned locations and a wider set of seven are shown separately. The two additional marsh gauges carry no direct DSM2 result here. Public forecast skill remains untested.

Repeated development replays with historical forcing. DSM2 QUAL covers only three shared dates. Five better aligned locations and a wider set of seven are shown separately. The two additional marsh gauges carry no direct DSM2 result here. Public forecast skill remains untested. September 18 has already been used by earlier experiments. It is disjoint from the main six, with no matched DSM2 comparison supplied here.

## Reproduction

Use the study guide and pinned inputs. Preserve the case clocks, station exclusions and earlier controls. Recreate intermediate arrays in separate private scratch.

## Record history

- 2026-12-29 · Registered the method and acceptance tests before looking at its results.
- 2026-12-29 · Recorded the results and the decision. No deployed settings changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-cloud-marshcarry-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-cloud-marshcarry-20261229.json)
