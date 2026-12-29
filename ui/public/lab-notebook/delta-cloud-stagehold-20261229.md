# Do different starting readings undo the benefit of a joint update?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-cloud-stagehold-20261229.html) · Bay-Delta water pathways · 2026-12-29 · completed

The gain survives changes to the prior sample time, scale and spatial operator.

## Question

The mixed daily and weekly anchor uses two sets of sensors with different response times.

## Method

Apply the full set of five earlier meter stresses to the median of the moving markers with the longest persistent marsh signal. Use +3%, −3%, 15 minutes earlier or later and whole-cell spatial support for the two ingredients together. Repeat with the relative inversion if it is available. Also test independent scales between the marshes. Compare later verification readings separately, including opposite errors.

## Measured

Use the existing six-case screen. Require finite nonnegative salt and relative transport residual under 1e-6. At least 24 matched readings per station and window. No loss above 5% in any of seven conductivity windows. Do not reduce wins over holding the last value overall or among excluded gauges. Average and median relative RMSE must not worsen overall or in week two. Check DSM2 QUAL on the three common dates at the seven nominal locations and five better matched ones, full duration and first five days. Do not recommend a physical change at the expense of any full-period win count. No hydraulic changes allowed in a salt-only trial. Follow favorable comparisons with an independent check and stress on starting data. No automatic live activation. The 17 recovered November sites and both mapped locations of two extra marsh sites are additional vetoes. Report any entry exceeding 5%.

## Results

The moving estimate ranged from 432.81 to 432.90 µS/cm across the seven perturbations, always with 97 wins over the last reading. The largest loss among protected checks was 4.15%.

The proportional alternative ranged from 432.89 to 432.97. Its largest relative deterioration was 3.34%. It kept 96 wins against holding. Reducing the input scale cost each method one of the 16 wider DSM2 wins.

## Physics

The clock and scale perturbations test dependence on common measurement errors. They do not certify gauge accuracy.

## Prediction

No large local penalty was detected on these stress cases. Rankings near a tie still switch.

## Decision

Carry the moving estimate forward as a separate research state. Require another date.

## Limitations

Repeated development replays with historical forcing. DSM2 QUAL covers only three shared dates. Five better aligned locations and a wider set of seven are shown separately. The two additional marsh gauges carry no direct DSM2 result here. Public forecast skill remains untested.

Repeated development replays with historical forcing. DSM2 QUAL covers only three shared dates. Five better aligned locations and a wider set of seven are shown separately. The two additional marsh gauges carry no direct DSM2 result here. Public forecast skill remains untested. September 18 has already been used by earlier experiments. It is disjoint from the main six, with no matched DSM2 comparison supplied here.

## Reproduction

Use the study guide and pinned inputs. Preserve the case clocks, station exclusions and earlier controls. Recreate intermediate arrays in separate private scratch.

## Record history

- 2026-12-29 · Registered the method and acceptance tests before looking at its results.
- 2026-12-29 · Recorded the results and the decision. No deployed settings changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-cloud-stagehold-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-cloud-stagehold-20261229.json)
