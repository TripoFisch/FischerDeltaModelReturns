# Does the gauge-only calculation beat the conditional hydraulic models on exactly the same dates?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/river-mouth-bayhistory-20261229.html) · Bay-Delta water pathways · 2026-12-29 · completed

Historical gauge-only forecasts and retrospective water simulations answer related but distinct questions.

## Question

A strong prior-only baseline should be judged on the same observations as both hydraulic models. A meter estimate cannot supply the unmeasured water between stations.

## Method

Use only the issue-time archive for the six restored conditional launches, 43 stations. Transfer every fixed conductivity forecast from the earlier instrument trial. No interpolation to missing stations. Compare the solver, the earlier point impulse, a single-tide correction, every independent prior-only gauge forecast, and QUAL on identical times. Report unavailable pairs and issue date. Preserve both strict and wider masks.

## Measured

Use the existing six-case screen. Require finite nonnegative salt and relative transport residual under 1e-6. At least 24 matched readings per station and window. No loss above 5% in any of seven conductivity windows. Do not reduce wins over holding the last value overall or among excluded gauges. Average and median relative RMSE must not worsen overall or in week two. Check DSM2 QUAL on the three common dates at the seven nominal locations and five better matched ones, full duration and first five days. Do not recommend a physical change at the expense of any full-period win count. No hydraulic changes allowed in a salt-only trial. Follow favorable comparisons with an independent check and stress on starting data. No automatic live activation. The 17 recovered November sites and both mapped locations of two extra marsh sites are additional vetoes. Report any entry exceeding 5%.

## Results

216 of 233 full station starts had support for an earlier gauge forecast. Across those, the release averaged 429.74 µS/cm, nine components 424.02, the four-component harmonic with a fitted starting level 435.51 and holding 600.45.

The fitted-level harmonic won 135 of 216 against holding but worsened 75 by over 5% against the release. It beat QUAL on 9 of 15 better-aligned checks and 14 of 21 wider pairs. Strict mean was 708.2 versus 616.2 for QUAL. Wider mean was 775.5 versus 859.4.

A first archive query used a NumPy timestamp that produced no rows. Using an integer second recovered the prior samples. The first pulse replay omitted the local-day availability guard. The corrected replay reproduced all preceding readouts before scoring.

## Physics

The independent gauge estimate sees prior water only. Hydraulic trajectories use historical boundary values. Even a perfectly paired score does not equalize available information.

## Prediction

Record availability and the larger errors at two additional sites change the interpretation of the aggregate.

## Decision

Retain the historical gauge baselines as controls only. Report all denominators.

## Limitations

Repeated development replays with historical forcing. DSM2 QUAL covers only three shared dates. Five better aligned locations and a wider set of seven are shown separately. The two additional marsh gauges carry no direct DSM2 result here. Public forecast skill remains untested.

Repeated development replays with historical forcing. DSM2 QUAL covers only three shared dates. Five better aligned locations and a wider set of seven are shown separately. The two additional marsh gauges carry no direct DSM2 result here. Public forecast skill remains untested. The six 2026 dates are known development records. The September 18 transfer is not pooled. Comparisons of point forecasts and historical hydraulic hindcasts describe matched errors, not equal information at issue.

## Reproduction

Use the study guide and pinned inputs. Preserve the case clocks, station exclusions and earlier controls. Recreate intermediate arrays in separate private scratch.

## Record history

- 2026-12-29 · Registered the method and acceptance tests before looking at its results.
- 2026-12-29 · Recorded the results and the decision. No deployed settings changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/river-mouth-bayhistory-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/river-mouth-bayhistory-20261229.json)
