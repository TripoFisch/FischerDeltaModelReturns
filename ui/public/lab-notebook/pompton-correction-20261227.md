# How long should the latest Little Falls reading influence a forecast?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/pompton-correction-20261227.html) · River budgets and transport · 2026-12-27 · completed

The available measurements could not support a seasonal test of the temporary correction. NOAA was closer on the September dates we could score.

## Question

Does fading the difference between the measured river and the two incoming forecasts help on earlier, untested months?

## Method

Repeat the matched comparison from April through September using a fixed twelve-hour decay of the initial flow error. Require a source timestamp before each issue.

## Measured

Same-clock errors, competing forecasts, holding and two controls at two assumed delays, missing measurements and dates.

## Results

The available measurements could not support a seasonal test of the temporary correction. NOAA was closer on the September dates we could score.

No spring start had a verified earlier reading. Only 24 summer starts qualified with a two-hour delay and 23 with a six-hour delay.

With a six-hour delay the adjustment missed by 18.01 m³/s, NOAA by 12.50 and holding by 18.79. Only three starts beat both controls.

## Physics

An initial difference between the measured and transferred flow can change in time. A twelve-hour decay is an assumption.

## Prediction

Neither delay met coverage or accuracy requirements. The largest individual start error exceeded 52 m³/s at both delays.

## Decision

Reject the fading correction. Preserve contemporary readings for future comparisons.

## Limitations

The source file had later modifications to the spring readings. Seasonal performance and leads beyond 42 hours remain untested.

## Reproduction

Use the attached field report for commands, revision, data requirements and cutoffs. Replay from the archived measurements and file receipts. Later retrievals can differ.

## Record history

- 2026-12-27 · 27 December 2026 UTC. Question and comparison registered before reviewing the new Pompton observations.
- 2026-12-27 · Results checked on 27 December UTC. Reject the fading correction. Preserve contemporary readings for future comparisons.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/pompton-correction-20261227.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/pompton-correction-20261227.json)
