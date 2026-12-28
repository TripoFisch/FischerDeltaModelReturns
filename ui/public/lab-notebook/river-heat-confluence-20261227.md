# Does tributary heat mix in the same proportion as the water?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/river-heat-confluence-20261227.html) · River budgets and transport · 2026-12-27 · completed

The revised balance mixed 10 and 18 °C water in equal flows to 14 °C. Reordering tributaries no longer changed the result.

## Question

The advection step carries the full local river flow, after which tributary heat is applied separately. Can that order distort branch fractions or generate water outside its source temperatures?

## Method

Isolate tributary mixing with no surface flux and fixed control volumes. Compare the current step to combining all known inflow temperatures simultaneously with the remaining main flow. Use downstream discharge including routed inflows. When tributary flow exceeds discharge, assume a local perfectly mixed loss of the excess and report that limitation. Keep discharge and water ledgers unchanged. Use incoming turnover for stability. Test unequal, multiple and dominant tributaries, reversed iteration order, missing observations and no-tributary controls.

## Measured

Require the exact one-step finite-volume heat balance on constant geometry, a steady mixing limit within numerical error, boundedness and order independence in all supported tests. Check a range of travel steps. Require unaltered weather-only output, original flow and station inputs and passing river and non-Bay regressions. Capture source hashes, run times and previous control.

## Results

The revised balance mixed 10 and 18 °C water in equal flows to 14 °C. Reordering tributaries no longer changed the result.

The previous calculation reached 31.26 °C with no source warmer than 18 °C. The new result stayed within the source temperatures across all 15 tests.

## Physics

Simultaneous incoming heat fluxes conserve energy on the test volumes. The stability step uses the full incoming turnover.

## Prediction

Numerical correctness only. No forecast gain has been measured.

## Decision

Retain the conservative heat update locally.

## Limitations

When side inflow exceeds local discharge, the excess is assumed to leave at mixed temperature. Heat exchange with a changing local storage volume is unresolved.

## Reproduction

Use the attached field report for commands, revision, data requirements and cutoffs. Check the archived summaries offline. Full extraction requires the original files. Use the preserved historical snapshots for exact comparisons.

## Record history

- 2026-12-27 · Registered on December 27 before testing this question.
- 2026-12-27 · Results checked on 27 December UTC. Retain the conservative heat update locally.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/river-heat-confluence-20261227.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/river-heat-confluence-20261227.json)
