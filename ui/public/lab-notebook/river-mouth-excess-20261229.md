# Does changing only the mean leave room for the solver tide?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/river-mouth-excess-20261229.html) · Bay-Delta water pathways · 2026-12-29 · completed

Keeping the modeled mean and changing just the oscillating signal yielded a striking difference in the DSM2 comparison.

## Question

The simple half-and-half forecast helps many high-error sites. It also smooths predicted oscillations and can be wrong in a location where the model tide is already right.

## Method

Decompose the physical and the prior-only 21-day forecasts into local 25-hour averages and zero-mean departures. Test half changes to the trend alone, the tide alone and both independently. Also apply the correction only to components consistent with the most recent observed peak-to-peak amplitude. Include zero and repeated-sum controls. No propagation into unmeasured channels.

## Measured

Use the existing six-case screen. Require finite nonnegative salt and relative transport residual under 1e-6. At least 24 matched readings per station and window. No loss above 5% in any of seven conductivity windows. Do not reduce wins over holding the last value overall or among excluded gauges. Average and median relative RMSE must not worsen overall or in week two. Check DSM2 QUAL on the three common dates at the seven nominal locations and five better matched ones, full duration and first five days. Do not recommend a physical change at the expense of any full-period win count. No hydraulic changes allowed in a salt-only trial. Follow favorable comparisons with an independent check and stress on starting data. No automatic live activation. The 17 recovered November sites and both mapped locations of two extra marsh sites are additional vetoes. Report any entry exceeding 5%.

## Results

A half change to the oscillation alone gave 405.91 µS/cm and won all 15 better-matched comparisons and 20 of 21 wider ones. Its wider error was 798.58 versus 859.41. The only loss was Port Chicago on November 2 by 2.7.

Full-window increases exceeded 5% at Grizzly Bay on August 19, Sherman Island on October 3 and False River on November 19. The largest shorter-window penalty reached 34.3%.

Changing the mean alone gave 373.40 with 45 full-interval violations. Both together reproduced 344.82. Allowing a tide change only when it matched recent amplitude better gave 416.14 with zero full violations but a 34.3% shorter loss.

## Physics

A 25-hour moving mean separates a background and a remaining oscillation. The residual includes amplitude, timing and other departures. It is not a pure phase shift.

## Prediction

A better tide estimate can be obscured by an incorrect local mean. Even the strong arithmetic result does not pass the local limits.

## Decision

Test a reliability weight and a strict phase-only calculation. Keep the conditional field intact.

## Limitations

Repeated development replays with historical forcing. DSM2 QUAL covers only three shared dates. Five better aligned locations and a wider set of seven are shown separately. The two additional marsh gauges carry no direct DSM2 result here. Public forecast skill remains untested.

Repeated development replays with historical forcing. DSM2 QUAL covers only three shared dates. Five better aligned locations and a wider set of seven are shown separately. The two additional marsh gauges carry no direct DSM2 result here. Public forecast skill remains untested. The six 2026 dates are known development records. The September 18 transfer is not pooled. Comparisons of point forecasts and historical hydraulic hindcasts describe matched errors, not equal information at issue.

## Reproduction

Use the study guide and pinned inputs. Preserve the case clocks, station exclusions and earlier controls. Recreate intermediate arrays in separate private scratch.

## Record history

- 2026-12-29 · Registered the method and acceptance tests before looking at its results.
- 2026-12-29 · Recorded the results and the decision. No deployed settings changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/river-mouth-excess-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/river-mouth-excess-20261229.json)
