# How much of the gain survives when the tide update and correction are both changed?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/river-mouth-handoff-20261229.html) · Bay-Delta water pathways · 2026-12-29 · completed

A rebuilt earlier week and one-tide point estimate gave a regional gain with an important input sensitivity.

## Question

Two apparent improvements can represent the same physical correction and make each other worse. Recheck the full chain from seven-day warmup through local readout.

## Method

Apply the frozen impulse and one-tide correction at instrument locations for the three independently recomputed warmup methods, with identical hydraulic inputs. Retain unchanged stations when unsupported. Preserve pulse, missing day, delayed timestamp and ±3% sensor stress. Recompute the paired QUAL comparisons against the original observations and check both denominators. Do not change terminal mass.

## Measured

Use the existing six-case screen. Require finite nonnegative salt and relative transport residual under 1e-6. At least 24 matched readings per station and window. No loss above 5% in any of seven conductivity windows. Do not reduce wins over holding the last value overall or among excluded gauges. Average and median relative RMSE must not worsen overall or in week two. Check DSM2 QUAL on the three common dates at the seven nominal locations and five better matched ones, full duration and first five days. Do not recommend a physical change at the expense of any full-period win count. No hydraulic changes allowed in a salt-only trial. Follow favorable comparisons with an independent check and stress on starting data. No automatic live activation. The 17 recovered November sites and both mapped locations of two extra marsh sites are additional vetoes. Report any entry exceeding 5%.

## Results

The release averaged 433.93 µS/cm. The continuous two-thirds field gave 431.81, the filtered impulse 430.59 and the impulse plus short background 429.13. 213 of 233 improved. Days one and two fell to 387.20 from 408.60 and day 14 to 432.99 from 434.73.

On the three matched starts the last option beat DSM2 QUAL 13 of 15 strict and 19 of 21 wider. The two losses were 1.84 at Collinsville and 1.16 at Antioch. Wider mean was 841.7 against 859.4. The first five days gave 18 of 21 at 824.9 versus 860.9.

It beat 98 of 231 held readings, and 112 of 218 on day 14. Lowering the prelaunch point observations 3% with the actual measurements held fixed worsened Mossdale on August 19 from 26.16 to 27.92 on days one and two, a 6.71% increase.

## Physics

Earlier comparisons varied both input and target scale together. Here the reference does not move with the starting measurement. The stricter sensitivity matters.

## Prediction

The outlying loss is small in absolute terms but crosses a rule stated before the run. The nominal mean is insufficient.

## Decision

Keep conditional. Test a minimum resolvable displacement and stronger attenuation.

## Limitations

Repeated development replays with historical forcing. DSM2 QUAL covers only three shared dates. Five better aligned locations and a wider set of seven are shown separately. The two additional marsh gauges carry no direct DSM2 result here. Public forecast skill remains untested.

Repeated development replays with historical forcing. DSM2 QUAL covers only three shared dates. Five better aligned locations and a wider set of seven are shown separately. The two additional marsh gauges carry no direct DSM2 result here. Public forecast skill remains untested. The six 2026 dates are known development records. The September 18 transfer is not pooled. Comparisons of point forecasts and historical hydraulic hindcasts describe matched errors, not equal information at issue.

## Reproduction

Use the study guide and pinned inputs. Preserve the case clocks, station exclusions and earlier controls. Recreate intermediate arrays in separate private scratch.

## Record history

- 2026-12-29 · Registered the method and acceptance tests before looking at its results.
- 2026-12-29 · Recorded the results and the decision. No deployed settings changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/river-mouth-handoff-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/river-mouth-handoff-20261229.json)
