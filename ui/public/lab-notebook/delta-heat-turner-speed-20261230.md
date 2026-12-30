# Can velocity uncertainty explain the direction error at Turner Cut?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-heat-turner-speed-20261230.html) · Bay-Delta water pathways · 2026-12-30 · completed

Turner velocity disagreed with the modeled direction during most of the simulated October pulse rise. The timing discrepancy survived large changes in assumed reading error.

## Question

How large would errors in the measured current need to be to reconcile the measured direction and tidal timing with the model?

## Method

Match unflagged velocity and discharge quarters from the seven earlier histories. Compare the nominal sign, inferred rounding and separate errors of 0.01, 0.03 and 0.05 metres per second.

Bound how far the measured twice-daily tidal phase could move even if each reading changed in the most favorable direction. Separately test one common offset.

## Measured

All starts reported velocity on increments of 0.01 feet per second. In October, 278 velocity and discharge pairs occurred while the modeled Vernalis signal rose above one percent.

## Results

Velocity was opposite the model on 150 of 278 quarters. Half a reporting step could reduce this only to 147. Independent changes of up to 0.03 metres per second left 102 conflicts, compared with 123 for a single zero offset. Even 0.05 left 51.

Reaching 90 percent sign agreement would need at least 0.067 metres per second of error allowance. The October velocity tide lagged the modeled discharge by 81.6 minutes. A 0.03 allowance still left at least 32.6 minutes.

## Physics

A nearly still current can reverse sign under small measurement errors. A constant offset does not alter the phase of a demeaned tidal component.

## Prediction

This checks a measured direction discrepancy, not a forecast.

## Decision

Retain the velocity evidence with its limitations and test changing effective area before attributing the discrepancy to a faulty instrument.

## Limitations

These are stress tests. No manufacturer uncertainty or independent calibration was available. A point velocity need not represent mean channel speed.

## Reproduction

Run review_velocity.py in the evidence folder to check scores and controls without private measurements. README.md describes how to rerun the measurements with the original private archives.

## Record history

- 2026-12-30 · Registered the question and comparison rules before examining the new evidence.
- 2026-12-30 · Velocity error alone failed to account for the simulated direction during the October rise.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-heat-turner-speed-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-heat-turner-speed-20261230.json)
