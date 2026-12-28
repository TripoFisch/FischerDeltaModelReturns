# Can the forecast join alone create a sustained shortfall at Gridley?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/feather-forecast-transition-20261227.html) · River budgets and transport · 2026-12-27 · completed

A flat forecast 8 m³/s below a steady gauge produced a 7.81 m³/s shortfall at Gridley on day two. The input difference is imposed in this test.

## Question

How large a flow error can a flat provider forecast introduce when the observed release remains steady?

## Method

Drive the real Feather routing kernel with constant flow of 40 m³/s, then offset only the Gridley forecast by minus 8 m³/s. Use a speed of 1 m/s and the configured chainages. Compare the existing 24 hour transition with carrying the observed level plus the future change. Also test a real falling hydrograph and a constant flow without any mismatch.

## Measured

Measure daily paired errors and interpolation weight at Gridley, Boyd’s Landing and release. Use a change in the provider forecast as a preservation check. Require an exact constant-state control. Reject a general adjustment if it suppresses a genuine drop or changes unaffected gauges materially.

## Results

A flat forecast 8 m³/s below a steady gauge produced a 7.81 m³/s shortfall at Gridley on day two. The input difference is imposed in this test.

The routed first day error was 4.44 m³/s. After the join, the release cell changed by 0.35 m³/s and Boyd’s Landing by 0.05 m³/s. The constant control stayed constant.

Preserving the measured offset would help if the river stayed steady. If the lower forecast proved correct, the offset would introduce the same error. Both rules preserved a falling forecast starting at the observed value.

## Physics

The station cell inherits about 97.6 percent of a persistent GRIC1 discrepancy under the fixed-speed routing test.

## Prediction

The historical 7.88 m³/s error is consistent with this mechanism. The provider values needed to test the cause were missing.

## Decision

Keep the existing transition. Record measured, supplied and joined values in future river assumptions to distinguish a bad starting value from a real change.

## Limitations

The original issue files for the ten Gridley starts are unavailable locally. These checks cannot establish a new forecast score.

The same five Windows publication tests fail before and after the changes. The Feather publication test passes. Recheck the platform-specific suite on Linux before deployment.

## Reproduction

Use the attached field report for commands, revision, data requirements and cutoffs. Check the archived summaries offline. Full extraction requires the original files. Later retrievals can differ.

## Record history

- 2026-12-27 · Registered on December 27 before testing this question.
- 2026-12-27 · Results checked on 27 December UTC. Keep the existing transition. Record measured, supplied and joined values in future river assumptions to distinguish a bad starting value from a real change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/feather-forecast-transition-20261227.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/feather-forecast-transition-20261227.json)
