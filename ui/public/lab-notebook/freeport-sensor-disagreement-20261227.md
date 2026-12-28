# Can paired thermometers flag a stalled water reading?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/freeport-sensor-disagreement-20261227.html) · Biological sidecar and ecological modifiers · 2026-12-27 · completed

A symmetric warning detected 54 of 65 differences over 3 °C after an initial eleven readings and cleared at the first agreement.

## Question

Can a warning recognize persistent sensor disagreement without blaming a specific provider or rejecting real temperature changes?

## Method

Apply both ways on the latest common sample only when both latest valid observations have exactly the same timestamp. Require 126 shared occupied hours over the past seven days, typical absolute difference at most 3 °C over that history and difference strictly above 3 °C at the final pair. Distinguish sustained disagreement when the final four hours each contain at least one paired sample and every difference exceeds that limit with the same sign. Report whether exactly one series was constant in that span. Give an explicit unassessed state on stale or missing pairs. No inference about which instrument is accurate. Check every common sample as well as issue starts and count recovery delays.

## Measured

Keep only a research diagnostic if it identifies the known persistent episode, clears at first agreement, is symmetric under source exchange, rejects gaps and passes synthetic cases of co-occurring abrupt cooling, delayed receipt, missingness, duplicate times, constant peers and a reversal of disagreement. Perturb later observations and confirm issue decisions are unchanged.

## Results

A symmetric warning detected 54 of 65 differences over 3 °C after an initial eleven readings and cleared at the first agreement.

Both sources were flat in 30 of the 54 windows. The warning matched when the feeds changed places and when later values were altered. We could assess 658 of 813 starts using observation times.

## Physics

Stalled readings can occur on both feeds at once. A disagreement does not identify a bad instrument.

## Prediction

This test diagnoses input disagreement only.

## Decision

Keep the warning as a research tool with an explicit unknown state.

## Limitations

The episode was already known. Independence of the feeds is unclear. Stored receipt times support none of 813 scheduled issues, so this is a historical measurement-time check. No matched outside forecast.

## Reproduction

Use the attached field report for commands, revision, data requirements and cutoffs. Check the archived summaries offline. Full extraction requires the original files. Use the preserved historical snapshots for exact comparisons.

## Record history

- 2026-12-27 · Registered on December 27 before testing this question.
- 2026-12-27 · Results checked on 27 December UTC. Keep the warning as a research tool with an explicit unknown state.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/freeport-sensor-disagreement-20261227.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/freeport-sensor-disagreement-20261227.json)
