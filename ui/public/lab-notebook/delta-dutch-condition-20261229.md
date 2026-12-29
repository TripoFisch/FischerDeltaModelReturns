# Why did the narrow new opening increase late Dutch Slough error?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-dutch-condition-20261229.html) · Bay-Delta water pathways · 2026-12-29 · completed

More exchange through the new cut makes Dutch Slough too fresh during the last four days of the November 19 trial.

## Question

Can a common source, the tidal phase, or a measurement outage explain the November loss?

## Method

Use the six prior cases, control and positive minimum and median transfers only. Separate 25-hour mean and anomaly contributions, examine the signed model-minus-observation error at DSJ, near stations and the late period with and without recovered observations. Relate phase and direction to the 274 flow and terminal traces where available. Do not change time labels or discard single anomalies from the primary score. Keep sensor hypotheses conditional on measured evidence.

## Measured

Attribution only. Do not remove any gauge, choose a coefficient or declare a station bad using its residual. Recheck independent verification masks and inspect support.

## Results

At 346 observations the original bias was −112.3 µS/cm and RMS error was 145.2. A narrow cut changed them to −122.7 and 154.0. The wider case reached −140.7 and 169.7.

On 365 observations including recovered readings the three errors are 148.0, 157.0 and 173.0 µS/cm. The original conclusion holds.

Of the 2,637 additional units of mean squared error for the narrow cut on the first screen, 2,458 come from successive 25-hour means. This is roughly 93%.

## Physics

The extra error comes mostly from the amount of salt remaining through a tidal day. A missed oscillation or a single gap is a weak explanation.

## Prediction

Adding the recovered observations worsens all three scores without reversing their order.

## Decision

Reject this late salt response as evidence for opening the cut. Trace the freshwater source and the local storage separately.

## Limitations

The 25-hour averages separate sustained and faster errors algebraically. They do not isolate a particular constituent or measure discharge through the new opening.

Use the existing six own-water development cases from August 19, September 3, October 3, October 18, November 2 at 08 UTC and November 19 at 12 UTC in 2026. Keep each original issue cutoff. The first five trace 336 hours and the last traces 332. For reconstruction, historical external forcing can contain information learned later. Do not touch protected cases. The physical control is the guarded initialization at 77abf861, with the same seven-day warm-up and the same 8 of 43 sites excluded from initialization. No competitor output may enter the solution. Cases are reused and their lead periods overlap. The observed times need not be the original delivery times. Site offset, depth, event-related gaps and instrument drift remain possible.

## Reproduction

Use the study guide and pinned inputs. Preserve the case clocks, station exclusions and earlier controls. Recreate intermediate arrays in separate private scratch.

## Record history

- 2026-12-29 · Registered the method and acceptance tests before looking at its results.
- 2026-12-29 · Recorded the results and the decision. No deployed settings changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-dutch-condition-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-dutch-condition-20261229.json)
