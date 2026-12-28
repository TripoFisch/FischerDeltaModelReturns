# Does the Oroville release rule conserve inflow at the storage limit?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/feather-storage-balance-20261227.html) · River budgets and transport · 2026-12-27 · completed

The old release calculation could drive the joined flow to zero from a full reservoir. The repaired rule conserves water across the tested steps.

## Question

Does the flood-control calculation deliver the same volume to the river that it removes from reservoir storage when the capacity limit is reached between steps?

## Method

Use known storage, inflow and controlled releases. Trace the crossing through release generation and extension onto the river grid. Compare the prior step rule with a volume-limited crossing and direct application of known release changes.

## Measured

Measure volume residuals, inferred cap overshoot and released flow after the join. Test an initially full pool, a partial step, a free pool, a fall in inflow, missing forecasts and an already high pool.

## Results

The old release calculation could drive the joined flow to zero from a full reservoir. The repaired rule conserves water across the tested steps.

With 90,000 m³ available and an 80 m³/s net inflow, the limit occurs 1,125 seconds into the hour. The first downstream hourly average is 80 m³/s. The old routed sequence implied 162,000 m³ of excess storage by the final step. The corrected sequence leaves exactly zero room.

A full initial pool now gives 25, 105, 105, 25 and 95 m³/s including the measured start. Existing excess remains until a drawdown. Unknown inflow stops the integration.

## Physics

Start from measured storage at issue. Keep only the volume that fits. Pass excess to the gauge without blending away the release change a second time.

## Prediction

The four controlled pool cases verify volume and timing. The local example below the limit offers no evidence this caused the historical Gridley error.

## Decision

Keep the accounting correction locally. Verify an actual crossing with time-stamped releases and downstream observations before deployment.

## Limitations

The original issue files for the ten Gridley starts are unavailable locally. These checks cannot establish a new forecast score.

The same five Windows publication tests fail before and after the changes. The Feather publication test passes. Recheck the platform-specific suite on Linux before deployment.

## Reproduction

Use the attached field report for commands, revision, data requirements and cutoffs. Check the archived summaries offline. Full extraction requires the original files. Later retrievals can differ.

## Record history

- 2026-12-27 · Registered on December 27 before testing this question.
- 2026-12-27 · Results checked on 27 December UTC. Keep the accounting correction locally. Verify an actual crossing with time-stamped releases and downstream observations before deployment.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/feather-storage-balance-20261227.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/feather-storage-balance-20261227.json)
