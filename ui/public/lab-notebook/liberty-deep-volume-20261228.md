# Is a large depth rescaling an artifact of matching inventory?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/liberty-deep-volume-20261228.html) · Bay-Delta river hydraulics · 2026-12-28 · completed

A separate volume below the active tide let the storage tests preserve their initial water.

## Question

Can we preserve the old water volume and the surveyed tide without stretching the entire deep basin?

## Method

The screening curve compressed below the entrance sill needs over ten times its initial below-zero volume. Replace that artifact with an explicitly effective, inactive volume below 0 m NAVD88 (or below the initial stage if lower). Preserve the active curve above this anchor and preserve the original bottom as a lower limit. Construct a monotone equivalent deep curve with a linear ramp and the exact required integral. Apply the same rule to direct, connected and travel before hydraulic evaluation. Archive the rejected scale factors.

## Measured

Reject if the original bottom leaves too little room, stage falls outside support, or the numerical volume differs by a part per million. Treat the deep shape as an accounting device. No bed depth claim.

## Results

All 18 date and curve combinations matched initial volume to within one part per million. Minimum volume during warmup and replay stayed above the accounting volume.

The equivalent lower ends ranged from about −2.80 m to −2.49 m. These are numerical bounds. They do not measure bed depth.

## Physics

The model never drew down into the assumed ramp on these dates.

## Prediction

The active storage curves now have comparable starting conditions.

## Decision

Retain the accounting method for these research runs only. Reject a run that reaches this artificial ramp.

## Limitations

Sturgeon 2.1.3 d4fb95ab plus the earlier guarded Delta restart (research_start.initialize, notebook manifest 84ed5c45). Use all six previous development starts in 2026, August 19, September 3, October 3 and 18 and November 2 at 08 UTC for 336 hours, November 19 at 12 UTC for 332. Use the same issue cutoff, physical clocks and eight stations excluded from the restart. Historical boundaries can be reconstructed after issue. No new real-time skill claims. Do not open the protected reserve. No production change.

These six development dates have been examined before. Apparent gains are descriptive. Sensor locations and provisional readings have uncertainty. No change was deployed.

## Reproduction

Use reproduce.md and receipts.json for the six starts and matching hashes. Recheck the saved comparisons in matched.md. Full numerical runs require the original private packages. The production runner is unnecessary.

## Record history

- 2026-12-28 · Registered before evaluating the new candidate.
- 2026-12-28 · Completed the registered checks on the research guest. Retain the accounting method for these research runs only. Reject a run that reaches this artificial ramp.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/liberty-deep-volume-20261228.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/liberty-deep-volume-20261228.json)
