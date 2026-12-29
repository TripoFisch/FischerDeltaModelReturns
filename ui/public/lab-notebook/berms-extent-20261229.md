# Check geographic support before allocating a Bay survey array

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/berms-extent-20261229.html) · Bay and coastal interfaces · 2026-12-29 · completed

A map patch outside the bed survey cannot support a gridded hydraulic test.

## Question

Can any of the three disputed areas fall outside the smaller pressure survey even if it is inside the Bay shoreline audit?

## Method

The first ownership attempt verified the 551 published channel IDs and reproduced their axes before stopping at a negative array dimension in the rectangular 60 m survey comparison. It produced no ownership report or changed model files. Keep the locked reader and original plans. Check each target polygon against the archived survey footprint before constructing pixel ranges. Retain all three targets and an explicit distinction between outside the survey and unmeasured elevations inside it.

Intersect each geographic polygon with the pressure survey rectangle in the same projected frame. An empty intersection has no supported pixels. Retain the original independent masks and exact full-area geometry in all other comparisons.

## Measured

Require the inside and outside areas to sum to the source patch within 0.1 m². Verify all pixel classes partition the sampled part exactly. Use no extrapolated bed or station substitutions.

## Results

The original allocation stopped on a negative array dimension before a full comparison. The registered replay detects an empty intersection.

All 2.12 km² of the Browns Island patch lie beyond this grid. About 0.309 km² of the northern patch is also outside. The southern patch is within the grid.

## Physics

Missing survey area does not imply missing water or zero depth.

## Prediction

The affected area is unsupported for a bed-based score.

## Decision

Report the uncovered area explicitly. Retain the original geographic comparison where supported.

## Limitations

Absence from the separate pressure survey gives no information about whether the network or the full Bay mesh represents a feature.

A physical model test cannot authorize an operational change. No deployment.

## Reproduction

Run quickcheck.py for the compact numerical audit, then use the linked replay guide for the complete computation. The input index distinguishes historical publications, station files and code identities.

## Record history

- 2026-12-29 · Registered hypotheses, calendar and acceptance rules before the calculation.
- 2026-12-29 · Report the uncovered area explicitly. Retain the original geographic comparison where supported.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/berms-extent-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/berms-extent-20261229.json)
