# Can a river retain the phase while its daily mean returns to that of the open water?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/river-mouth-anchor-20261229.html) · Bay-Delta water pathways · 2026-12-29 · completed

The rapidly flushed limit was the most conservative way to retain part of the earlier signal.

## Question

A reservoir can have a long memory of a start offset while a fast channel loses the signal over a fraction of a tide. Recovering older water may preserve an earlier offset.

## Method

Remove the filtered start difference first. Transfer only the part of the later meter and solver mismatch that retains its sign. Attenuate according to relative net displacement over a half-tidal excursion or to the running fraction of the previous week range already traversed. Compare with a method driven solely by outward travel and a no-flow identity check.

## Measured

Use the existing six-case screen. Require finite nonnegative salt and relative transport residual under 1e-6. At least 24 matched readings per station and window. No loss above 5% in any of seven conductivity windows. Do not reduce wins over holding the last value overall or among excluded gauges. Average and median relative RMSE must not worsen overall or in week two. Check DSM2 QUAL on the three common dates at the seven nominal locations and five better matched ones, full duration and first five days. Do not recommend a physical change at the expense of any full-period win count. No hydraulic changes allowed in a salt-only trial. Follow favorable comparisons with an independent check and stress on starting data. No automatic live activation. The 17 recovered November sites and both mapped locations of two extra marsh sites are additional vetoes. Report any entry exceeding 5%.

## Results

Retaining an aligned background discrepancy without loss gave 370.52 µS/cm, with 26 full-period violations. Allowing local water to return by signed net travel gave 408.99 with four.

Irreversible attenuation by travel divided by the previous half-tidal excursion gave 427.98, compared with 429.13 without this change. The largest nominal loss was 3.7% across leads. It beat 98 of 231 held readings, 13 of 15 strict and 19 of 21 wider QUAL comparisons.

Holding the peak net displacement as a memory gave 418.04. Its largest shorter-window increase was 13.0%.

## Physics

Local displacement is a tracer memory proxy. It does not prove a water parcel followed the same course back through all junctions.

## Prediction

The small gain is a candidate for replication rather than an operational change.

## Decision

Retain as research. Compare with frequency-specific corrections on the same support.

## Limitations

Repeated development replays with historical forcing. DSM2 QUAL covers only three shared dates. Five better aligned locations and a wider set of seven are shown separately. The two additional marsh gauges carry no direct DSM2 result here. Public forecast skill remains untested.

Repeated development replays with historical forcing. DSM2 QUAL covers only three shared dates. Five better aligned locations and a wider set of seven are shown separately. The two additional marsh gauges carry no direct DSM2 result here. Public forecast skill remains untested. The six 2026 dates are known development records. The September 18 transfer is not pooled. Comparisons of point forecasts and historical hydraulic hindcasts describe matched errors, not equal information at issue.

## Reproduction

Use the study guide and pinned inputs. Preserve the case clocks, station exclusions and earlier controls. Recreate intermediate arrays in separate private scratch.

## Record history

- 2026-12-29 · Registered the method and acceptance tests before looking at its results.
- 2026-12-29 · Recorded the results and the decision. No deployed settings changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/river-mouth-anchor-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/river-mouth-anchor-20261229.json)
