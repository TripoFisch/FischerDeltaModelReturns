# Does limiting to an earlier instrument disagreement improve the worst cases?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-cloud-minimax-20261229.html) · Bay-Delta water pathways · 2026-12-29 · completed

Small disagreement caps did not reliably prevent a worse prediction.

## Question

A meter that remains within the model spread does not justify a large point correction.

## Method

Separately limit the correction to the absolute median recent disagreement and its lower quartile, using the preceding 25 hours of simultaneous samples only. Include the local error spread and robust median step. At the eight omitted locations keep the unedited values when no prehistory exists. Show how many gauges actually received any change. Retain the hydraulic reference for zero support and an exact null test.

## Measured

Freeze all formulae and eligibility rules before computing paired results. Require at least 126 of 168 preceding hourly slots and a recent reading, then at least 24 paired target readings. Show week two, day 14 and seven original veto periods. For candidate transfer require improved mean and median, no loss in held-reading or standard DSM2 wins and no station-period more than 5% worse. Evaluate the eight omitted gauges separately and only use their own earlier history in a clearly identified point-product comparator.

## Results

Of 233 periods, 172 could use the local warm-up residual. Bounding by its median gave 408.68 µS/cm and by its lower quartile 409.43. These produced 114 and 113 wins over persistence, with 164 and 157 failed checks across the seven windows.

Bounding by the median consecutive change gave 432.53 and five over-limit windows. Median scatter gave 425.27 and 110.

## Physics

Tight caps on input changes can still be large compared with a small existing error.

## Prediction

All four versions failed one or more protected windows.

## Decision

Keep the control and examine a separately signed offset.

## Limitations

Repeated development replays with historical forcing. DSM2 QUAL covers only three shared dates. Five better aligned locations and a wider set of seven are shown separately. The two additional marsh gauges carry no direct DSM2 result here. Public forecast skill remains untested.

This predicts what the sensor may read. The water, temperature, salt mass and station-independent maps are untouched. The conditional model uses later field boundary values. The cadence and availability of earlier observations are reconstructed. Seeing the same six cases repeatedly is development, not blind validation.

## Reproduction

Use the study guide and pinned inputs. Preserve the case clocks, station exclusions and earlier controls. Recreate intermediate arrays in separate private scratch.

## Record history

- 2026-12-29 · Registered the method and acceptance tests before looking at its results.
- 2026-12-29 · Recorded the results and the decision. No deployed settings changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-cloud-minimax-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-cloud-minimax-20261229.json)
