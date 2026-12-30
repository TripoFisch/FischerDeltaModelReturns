# Which thermometer errors should inform tomorrow's temperature range?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-heat-pooling-20261230.html) · Bay-Delta water pathways · 2026-12-30 · completed

Mixing local and shared temperature errors improved the average score but made the hardest event less reliable. October 3 coverage fell below half.

## Question

Can borrowing a limited amount of evidence from other stations keep a useful 80% temperature range at sparsely observed sites without hiding a poor day?

## Method

Replay the earlier 80% ranges, then compare local and shared errors using three kinds of partial pooling. Give each completed start equal influence before applying any partial pooling.

## Measured

Test coverage, full width, penalties for missed readings, newly dated starts, each lead, each sensor, leave-one-start and leave-one-sensor sensitivity.

## Results

We reproduced the previous ranges on the same 26,382 quarters. For an 80% target the original band covered 76.4%. Partial pooling covered 75.5%, with full width 1.549 °C against 1.564.

The penalty including width and misses dropped from 2.351 to 2.293 °C. This gain survived every single-date and single-site omission from scoring. Worst-start coverage dropped from 51.3% to 47.6%.

Adaptive pooling raised the lowest gauge coverage to 60.1%, but the weakest start still covered only 51.2%.

## Physics

A thermometer provides many successive readings during the same event. Balancing whole events limits the weight of long, uninterrupted reports. It does not remove shared weather errors.

## Prediction

Average uncertainty improved slightly at the expense of protection during one difficult event. The geographic grouping and variance estimates did not resolve it.

## Decision

Reject the proposed margins for publication. Preserve gauge and start coverage alongside the average.

## Limitations

Four related development starts from October and November 2026 use reconstructed hydraulics. All earlier training readings have late or unconfirmed retrieval times. These historical calculations cannot establish operational reliability.

At most six preceding weather windows were available. A single cold spell can shift these estimates.

## Reproduction

Use the comparison guide from the project root. The checks work with the committed reports. Reproduction from measurements requires the verified private archives.

## Record history

- 2026-12-30 · Registered before evaluation.
- 2026-12-30 · Reject the proposed margins for publication. Preserve gauge and start coverage alongside the average.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-heat-pooling-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-heat-pooling-20261230.json)
