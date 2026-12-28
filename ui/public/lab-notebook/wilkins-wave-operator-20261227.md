# Can a portable routing function safely use a wave already in motion?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/wilkins-wave-operator-20261227.html) · River budgets and transport · 2026-12-27 · completed

The separate two-station operator reproduced the earlier estimates and passed all 17 new controls, including six signed pulse checks.

## Question

Can an optional two-gauge method compute the same warning using existing causal routing without risking future leakage, stale inputs or creation of flow?

## Method

Implement a separate experimental function with explicit availability cutoff, timestamps in seconds, nonnegative travel, monotone series and bounded interpolation. Reuse the delayed operator. Test exact and fractional transits, entirely elapsed signals, the issue anchor, transfer of signed complete pulses at two spacings and other distances, data gaps and missing anchors, malformed inputs, impossible negative outputs and post-issue sentinels. Compare with the prior independent implementation including its available gauge windows.

## Measured

Require 1e-6 discharge agreement and 1e-9 relative integrated closed-pulse error or better, no negative estimates, explicit unsupported values and no change to any normal forecast path. Only retain as an experimental option if the code passes and immediate and delayed development cases both improve first-transit or first-six-hour RMS and MAE in April and November. Any extra-season losses must be reported. Run routing and neighboring region checks.

## Results

The separate two-station operator reproduced the earlier estimates and passed all 17 new controls, including six signed pulse checks.

Across 882 starts and four assumed delays, all estimates matched the independent single-reach calculation within 0.000001 m³/s. Invalid inputs were rejected and unsupported or negative estimates returned missing. The full guest rerun passed 67 checks.

## Physics

Closed pulses preserved signed volume at the shifted knots to the specified tolerance. Production paths remain unchanged.

## Prediction

The numerical and causality tests support the implementation. Forecast evidence is confined to the local historical comparisons.

## Decision

Retain the optional operator for research. Test downstream consequences separately.

## Limitations

Starts six hours apart overlap. Records could have been revised after issue. These are historical measurement-time tests. No production forecast was changed or independently verified.

## Reproduction

Use the attached field report for commands, revision, data requirements and cutoffs. Check the archived summaries offline. Full extraction requires the original files. Use the preserved historical snapshots for exact comparisons.

## Record history

- 2026-12-27 · Registered on December 27 before testing this question.
- 2026-12-27 · Results checked on 27 December UTC. Retain the optional operator for research. Test downstream consequences separately.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/wilkins-wave-operator-20261227.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/wilkins-wave-operator-20261227.json)
