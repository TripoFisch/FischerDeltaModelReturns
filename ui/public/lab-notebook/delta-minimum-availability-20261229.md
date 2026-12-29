# How sensitive are the reported results to stale and missing gauges?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-minimum-availability-20261229.html) · Bay-Delta water pathways · 2026-12-29 · completed

Removing suspect readings changes just one win. The model’s weak performance against the last reading is widespread.

## Question

Reporting gaps and low observation counts can give a handful of tidal peaks the weight of a complete forecast. Is that affecting the ranking?

## Method

On the six fixed verification windows, compare all eligible station periods with half-hour-bin or tidal-cycle coverage criteria, 75% quarter-hour coverage and an even-by-day summary. Include eligible exclusions, gross paired hold error, station-first, period-first and median relative skill. Count constant flat segments and isolated jumps that reverse in the next reading, with and without those suspect times. Use a robust local scale and report the effect without declaring the instrument wrong.

## Measured

Keep the original 24-reading rule as the primary outcome. Never discard values because their disagreement with the model is large. Any alternative weight or filter remains a sensitivity only. Report missing support and repeated observations explicitly.

## Results

Sturgeon won 96 of 231 paired comparisons and at 17 of 42 sites after averaging within each site. Its mean station error of 436.12 µS/cm beat holding at 601.71 because of large gains at a few high-error sites. The median station-period error was 19.96% higher than holding.

The median win was 36.38% and the median loss 85.25%. Requiring 75% coverage left 89 wins of 216. Equal weight per day gave 96 of 231. Requiring coverage across at least 90% of half-day blocks gave 95 of 230.

Of 294,497 paired readings, 226 had abrupt one-sample reversals and 3,647 lay in long flat runs. Masking both left 97 wins of 231. Those flags were assigned without looking at model predictions.

## Physics

A flat reading may represent stable fresh water and an abrupt change may be a real pulse. These are sensitivities only.

## Prediction

Station coverage and isolated events do not explain the majority of losses. Error in background concentration remains important.

## Decision

Keep the full measurements, the primary eligibility rule and the gauge-quality sensitivity. Do not exclude sites based on model errors.

## Limitations

Tidal blocks are fixed twelve-hour windows. They do not identify exact tidal phase. The flat-run check spans six hours at the nominal quarter-hour cadence.

Use the existing six own-water development cases from August 19, September 3, October 3, October 18, November 2 at 08 UTC and November 19 at 12 UTC in 2026. Keep each original issue cutoff. The first five trace 336 hours and the last traces 332. For reconstruction, historical external forcing can contain information learned later. Do not touch protected cases. The physical control is the guarded initialization at 77abf861, with the same seven-day warm-up and the same 8 of 43 sites excluded from initialization. No competitor output may enter the solution. Cases are reused and their lead periods overlap. The observed times need not be the original delivery times. Site offset, depth, event-related gaps and instrument drift remain possible.

## Reproduction

Use the study guide and pinned inputs. Preserve the case clocks, station exclusions and earlier controls. Recreate intermediate arrays in separate private scratch.

## Record history

- 2026-12-29 · Registered the method and acceptance tests before looking at its results.
- 2026-12-29 · Recorded the results and the decision. No deployed settings changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-minimum-availability-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-minimum-availability-20261229.json)
