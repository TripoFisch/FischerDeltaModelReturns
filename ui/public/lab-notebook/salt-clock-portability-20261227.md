# Does the gauge coverage rule survive a change in model step or neighbouring gauges?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/salt-clock-portability-20261227.html) · Forecast verification · 2026-12-27 · completed

With the current shared count a gauge with all 25 hourly readings loses eligibility as soon as a neighbour reports every 15 minutes. Counting occupied hours independently preserves the same innovation.

## Question

Can the same independent-hour calculation work with other model clocks and preserve the original safety checks?

## Method

Build a research-only analysis using the ordinary station sampler and innovation rule with a physical step duration and at most one coverage vote per hour. Exercise the same measurements on one-, five- and fifteen-minute model steps. Include a full hourly gauge with one quarter-hour neighbour, partial coverage at 12 and 13 hours, an excessive reading, below-base readings, a missing model sample, and future changes. Also compare the production-size five-minute replay with the prior fixed-step bay_port method before relying on the new method.

## Measured

Require identical decisions and innovations under clock changes for the same physical support, no future sensitivity, acceptance at 13 hours and refusal at 12 of 25. Preserve the station mean and fault exclusions. Require agreement with the earlier research implementation at the existing clock on the three full and three thinned cases. Keep experimental if the skill tests are inconclusive.

## Results

With the current shared count a gauge with all 25 hourly readings loses eligibility as soon as a neighbour reports every 15 minutes. Counting occupied hours independently preserves the same innovation.

The new rule admitted 13 hours and declined 12 on the one-, five- and fifteen-minute model clocks. A missing model value dropped the thirteenth hour. The excessive reading and the below-base pair stayed excluded. Later readings made no difference. The full-hour innovation remained 0.105361.

On all three historical schedules and their reduced versions, the portable calculation agreed with the earlier five-minute research method.

## Physics

A different gauge's reporting frequency cannot change how many hours this station covered.

## Prediction

The rule resolves an eligibility inconsistency. Only a matched replay can test its effect on predictions.

## Decision

Retain the independent-hour implementation for controlled studies. Keep the operating rule unchanged.

## Limitations

These are reused historical periods with some later boundary information. The forecast comparisons pair each model and hold on the same clocks. The available evidence does not establish skill against an independent DSM2 forecast with this update.

The 25-hour rule assumes a regular model step that divides the hour. One occupied hour does not guarantee uniform sampling within that hour.

## Reproduction

Use the attached field report for commands, revision, data requirements and cutoffs. Check the archived summaries offline. Full extraction requires the original files. Use the preserved historical snapshots for exact comparisons.

## Record history

- 2026-12-27 · Registered on December 27 before testing this question.
- 2026-12-27 · Results checked on 27 December UTC. Retain the independent-hour implementation for controlled studies. Keep the operating rule unchanged.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/salt-clock-portability-20261227.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/salt-clock-portability-20261227.json)
