# Does a measured weekly depth contrast improve salt delivery into the Delta?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/inlet-mean-stratification-20261227.html) · Delta salinity · 2026-12-27 · completed

The weekly depth difference reduced inland absolute error from 885 to 776 µS/cm versus the single-depth tide. The original input still did better at 748.

## Question

Does accounting for a saltier lower layer help at the inland gauges without setting an arbitrary load?

## Method

Treat Martinez as the upper layer. At each step after issue add half the signed mean lower-minus-upper difference measured during the previous week at Benicia Bridge. This is an idealized two-layer cross section with equal throughflow.

## Measured

Compare the conductivity carried by incoming water and the withheld daily station errors. Check that the difference in the transport ledger agrees with the independently integrated perturbation.

## Results

The weekly depth difference reduced inland absolute error from 885 to 776 µS/cm versus the single-depth tide. The original input still did better at 748.

Port Chicago was 17% worse than the original. Both mass ledgers closed within 0.13 parts per million.

## Physics

The depth correction restored much of the incoming salt but its assumed flow shares are unmeasured.

## Prediction

Both absolute and RMS errors exceeded the original on 58 station-days.

## Decision

Reject the weekly correction.

## Limitations

The relative layer volumes and Martinez sampling depth are unverified. Only five inland stations contributed, and the final day is partial.

Only one historical event, with revised observations, overlapping starts and no matched competing forecast. Availability by issue time is unverified.

## Reproduction

Use the attached field report for commands, revision, data requirements and cutoffs. Check the archived summaries offline. Full extraction requires the original files. Use the preserved historical snapshots for exact comparisons.

## Record history

- 2026-12-27 · Registered on December 27 before testing this question.
- 2026-12-27 · Results checked on 27 December UTC. Reject the weekly correction.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/inlet-mean-stratification-20261227.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/inlet-mean-stratification-20261227.json)
