# Does the changing contrast between surface and deep water matter during the tide?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/inlet-tidal-stratification-20261227.html) · Delta salinity · 2026-12-27 · completed

Changing the depth difference with the tide raised inland absolute error to 800 µS/cm, versus 776 with the fixed difference and 748 for the original.

## Question

Can a tide-dependent vertical contrast improve on both the fixed contrast and the single-depth boundary?

## Method

Replace the previous weekly mean difference with an intercept, M2 and K1 sine and cosine fit to the same pairs at their actual times. Require full rank, bound the contrast by its measured training range and evaluate it at five-minute steps. Keep the layer weights equal.

## Measured

Apply the same inflow and gauge checks. Also require lower paired daily absolute error than the fixed contrast to justify adding tidal dependence.

## Results

Changing the depth difference with the tide raised inland absolute error to 800 µS/cm, versus 776 with the fixed difference and 748 for the original.

The last reading scored 793. Port Chicago lost 33% against the original.

## Physics

The changing contrast reduced salt on incoming water despite a similar average over time.

## Prediction

The main and neighboring tests fail on the same 58 station-days.

## Decision

Reject this inlet change.

## Limitations

The relative layer volumes and Martinez sampling depth are unverified. Only five inland stations contributed, and the final day is partial.

Only one historical event, with revised observations, overlapping starts and no matched competing forecast. Availability by issue time is unverified.

## Reproduction

Use the attached field report for commands, revision, data requirements and cutoffs. Check the archived summaries offline. Full extraction requires the original files. Use the preserved historical snapshots for exact comparisons.

## Record history

- 2026-12-27 · Registered on December 27 before testing this question.
- 2026-12-27 · Results checked on 27 December UTC. Reject this inlet change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/inlet-tidal-stratification-20261227.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/inlet-tidal-stratification-20261227.json)
