# How sensitive are transported corrections to how and where we measure?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-cloud-passive-20261229.html) · Bay-Delta water pathways · 2026-12-29 · completed

Using the median discrepancy over one lunar day reduces sensitivity to a short interval of bad readings.

## Question

The 6.21-hour relaxation clears the original 43 stations. A few tenths of a percent of skill could be erased by sensor error.

## Method

Repeat the three direct half-tide settings with a ±3 percent prior scale, 15-minute prior shift either way and the whole-cell location. Change the innovation and its source only, holding the standard initialization and observed-period targets fixed. Check every verification stress separately. Keep the physically eligible anchors unchanged and expose any failure.

## Measured

Use the existing six-case screen. Require finite nonnegative salt and relative transport residual under 1e-6. At least 24 matched readings per station and window. No loss above 5% in any of seven conductivity windows. Do not reduce wins over holding the last value overall or among excluded gauges. Average and median relative RMSE must not worsen overall or in week two. Check DSM2 QUAL on the three common dates at the seven nominal locations and five better matched ones, full duration and first five days. Do not recommend a physical change at the expense of any full-period win count. No hydraulic changes allowed in a salt-only trial. Follow favorable comparisons with an independent check and stress on starting data. No automatic live activation.

## Results

All fifteen variants passed the ordinary station-period threshold on the unchanged verifying readings. Increasing the earlier reading by 3% while decreasing the later reading by 3% exposed a 5.32% loss for the direct marker and 5.05% for the proportional one.

At Doughty Cut on the first two August days the first stress raised RMS error from 21.95 to 23.12 µS/cm. The median version reached 22.60. Its largest original-station loss over all earlier and verifying stresses was 4.15%.

At nominal support the median marker gave 432.91 against 433.93, improving 201 of 233 and beating holding 97 of 231. DSM2 wins were 12 of 15 and 16 of 21. The separate marsh mean was 4,031.35 against 4,030.96.

## Physics

The median suppresses a tidal extreme. Opposite calibration errors represent a stress case and are not a diagnosis of the Doughty Cut sensor.

## Prediction

More stable network performance, still weaker at the additional sites.

## Decision

Keep the median for the joint western experiment. Do not promote it alone.

## Limitations

Repeated development replays with historical forcing. DSM2 QUAL covers only three shared dates. Five better aligned locations and a wider set of seven are shown separately. The two additional marsh gauges carry no direct DSM2 result here. Public forecast skill remains untested.

Use the existing six own-water development cases from August 19, September 3, October 3, October 18, November 2 at 08 UTC and November 19 at 12 UTC in 2026. Keep each original issue cutoff. The first five trace 336 hours and the last traces 332. For reconstruction, historical external forcing can contain information learned later. Do not touch protected cases. The physical control is the guarded initialization at 77abf861, with the same seven-day warm-up and the same 8 of 43 sites excluded from initialization. No competitor output may enter the solution. Cases are reused and their lead periods overlap. The observed times need not be the original delivery times. Site offset, depth, event-related gaps and instrument drift remain possible.

## Reproduction

Use the study guide and pinned inputs. Preserve the case clocks, station exclusions and earlier controls. Recreate intermediate arrays in separate private scratch.

## Record history

- 2026-12-29 · Registered the method and acceptance tests before looking at its results.
- 2026-12-29 · Recorded the results and the decision. No deployed settings changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-cloud-passive-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-cloud-passive-20261229.json)
