# Does joining the river forecast to the last reading help?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/upper-sacramento-join-20261227.html) · River budgets and transport · 2026-12-27 · completed

The one-day handoff slightly improved the station input at Bend Bridge and Colusa and worsened it at Wilkins Slough.

## Question

At the three main-stem Sacramento gauges does the existing one-day handoff from observation to CNRFC improve accuracy?

## Method

Use the published river forcing path at its 900-second clock, with no observations past issue, the configured one-day blend, and only the archived issue from the three-site forecast experiment. Reconstruct the forcing at the stations only. Check the in-memory store and adapter against a direct independent calculation of the joins. Compare at common native hours with unshifted CNRFC and the one-hour freshness hold. If model input histories lack an observation at issue, report the actual age. Explicitly check invariance to later observations.

## Measured

Report initial mismatch, exact routing input at 1, 6, 12, 24 and 48 hours, daily RMS, bias, absolute error, integrated volume change and any gaps. Report each gauge individually. Highlight losses. Require non-inferior overall RMS through hour 24 at all three sites to recommend further study of this join. No fitting of a decay time.

## Results

The one-day handoff slightly improved the station input at Bend Bridge and Colusa and worsened it at Wilkins Slough.

On the 15 available hours RMS changed from 1.986 to 1.985, 1.128 to 1.080 and 0.481 to 0.537 m³/s. Integrated input changed by +63, −4268 and −4216 m³. There is no native 24-hour value to test.

The station code matched a separate reconstruction and gave identical results when later observations changed.

## Physics

Joining preserves the initial discharge but can shift the next hours away from later readings.

## Prediction

The rule did not clear all three sites and the window lacks nine hours of the first day.

## Decision

Leave the existing join in place. Do not infer a new blending duration.

## Limitations

The archived issue has only 15 future hours. The provider's full forecast horizon is unknown here. The input comparison uses a historical station record whose issue-time availability could not be confirmed.

The station input is only one part of the routing calculation.

## Reproduction

Use the attached field report for commands, revision, data requirements and cutoffs. Check the archived summaries offline. Full extraction requires the original files. Use the preserved historical snapshots for exact comparisons.

## Record history

- 2026-12-27 · Registered on December 27 before testing this question.
- 2026-12-27 · Results checked on 27 December UTC. Leave the existing join in place. Do not infer a new blending duration.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/upper-sacramento-join-20261227.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/upper-sacramento-join-20261227.json)
