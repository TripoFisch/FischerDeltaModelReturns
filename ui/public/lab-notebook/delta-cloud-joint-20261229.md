# Do small independent changes fit together?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-cloud-joint-20261229.html) · Bay-Delta water pathways · 2026-12-29 · completed

A local marsh correction and a separate moving marker can coexist. Reusing a broader inversion as well was too aggressive.

## Question

The western two stations help local salt levels while time-ordered markers damped over a half tide help several more distant stations. Are those effects complementary?

## Method

Keep the earlier simple local correction and the point-inverse plus local correction. Fill only their unexplained marker fraction with the earlier chronological marker, and in reverse order. Compare the two contributions with the point inverse alone, with transported markers alone and with a symmetric average. Include both separate marsh mappings. Do not tune a gain.

## Measured

Use the existing six-case screen. Require finite nonnegative salt and relative transport residual under 1e-6. At least 24 matched readings per station and window. No loss above 5% in any of seven conductivity windows. Do not reduce wins over holding the last value overall or among excluded gauges. Average and median relative RMSE must not worsen overall or in week two. Check DSM2 QUAL on the three common dates at the seven nominal locations and five better matched ones, full duration and first five days. Do not recommend a physical change at the expense of any full-period win count. No hydraulic changes allowed in a salt-only trial. Follow favorable comparisons with an independent check and stress on starting data. No automatic live activation.

## Results

Earlier marsh signal first, marker first and equal averaging of those two gave the same ordinary result to two decimals, 432.84 µS/cm. There were 212 improvements out of 233, 97 wins against holding in 231, and no nominal violations.

The first order reduced agency-location RMS from 4,030.96 to 3,240.63 across twelve cases, improving ten. It beat holding in five. At the tighter DSM2 sites the mean was 606.94 versus 616.17 over the full period and 591.89 versus 606.86 in the first five days, each with 12 of 15 wins.

When both the existing point inversion and marker influenced the same sites, all six orders with the wider or sparse correction failed one nominal window and deteriorated up to 7.45% under stress.

## Physics

Coverage prevents double-counting an individual cell but cannot remove overlap farther downstream.

## Prediction

The locations benefit from different sources of information. Historical errors are still larger than holding at most gauges.

## Decision

Check the moving median and a separate inverted field with local marsh support. Keep joint and individual measurements separate.

## Limitations

Repeated development replays with historical forcing. DSM2 QUAL covers only three shared dates. Five better aligned locations and a wider set of seven are shown separately. The two additional marsh gauges carry no direct DSM2 result here. Public forecast skill remains untested.

Use the existing six own-water development cases from August 19, September 3, October 3, October 18, November 2 at 08 UTC and November 19 at 12 UTC in 2026. Keep each original issue cutoff. The first five trace 336 hours and the last traces 332. For reconstruction, historical external forcing can contain information learned later. Do not touch protected cases. The physical control is the guarded initialization at 77abf861, with the same seven-day warm-up and the same 8 of 43 sites excluded from initialization. No competitor output may enter the solution. Cases are reused and their lead periods overlap. The observed times need not be the original delivery times. Site offset, depth, event-related gaps and instrument drift remain possible.

## Reproduction

Use the study guide and pinned inputs. Preserve the case clocks, station exclusions and earlier controls. Recreate intermediate arrays in separate private scratch.

## Record history

- 2026-12-29 · Registered the method and acceptance tests before looking at its results.
- 2026-12-29 · Recorded the results and the decision. No deployed settings changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-cloud-joint-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-cloud-joint-20261229.json)
