# Where does the Sacramento water-level tide start to diverge?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/sacramento-tide-growth-20261227.html) · River budgets and transport · 2026-12-27 · completed

On the shared clock the relative amplitude error grew inland from 1.066 times the boundary ratio at Rio Vista to 1.495 above the Delta Cross Channel.

## Question

Do increasing amplitude and timing errors align with particular stretches and with divergence in the local discharge?

## Method

Recover original DSM2 channel levels at both ends with bed correction. Use the confirmed assignments from dsm2.toml, including existing Freeport 414 and Sacramento 421. Score each range and the available common clock across the river. Include exact stage boundary and FPT and SDC checks against the previous hydraulic experiment. Keep endpoints as a sensitivity. If other gauge pairs are available, measure ratios of observed and predicted semidiurnal amplitudes relative to Martinez to separate input bias and river response.

## Measured

Use exact observations and no interpolation for scoring. Report error growth and phase shifts when more than one supported location can be matched. Do not turn the series into a reach correction. Require consistency of the computed FPT and SDC reference with the archived November replay to use it as a partial hydraulic benchmark.

## Results

On the shared clock the relative amplitude error grew inland from 1.066 times the boundary ratio at Rio Vista to 1.495 above the Delta Cross Channel.

At the cross channel itself the ratio was 1.615. The flow archive there lacked 98.5 consecutive hours between readings. Freeport and Sacramento matched the earlier extraction.

## Physics

The fork area shows a stronger discrepancy than the estuary entrance. This does not isolate a cause.

## Prediction

The shared-input solutions also overpredicted the Sutter flow tide.

## Decision

Investigate the gate timing and missing records separately before any change.

## Limitations

The shared clock contains 802 times from one historical event. Gauge and channel averages may differ. Observation revisions are possible and the original time of receipt is unknown.

## Reproduction

Use the attached field report for commands, revision, data requirements and cutoffs. Check the archived summaries offline. Full extraction requires the original files. Use the preserved historical snapshots for exact comparisons.

## Record history

- 2026-12-27 · Registered on December 27 before testing this question.
- 2026-12-27 · Results checked on 27 December UTC. Investigate the gate timing and missing records separately before any change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/sacramento-tide-growth-20261227.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/sacramento-tide-growth-20261227.json)
