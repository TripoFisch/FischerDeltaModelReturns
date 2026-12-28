# Does splitting the branches preserve the combined water balance?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/feather-storage-budget-20261227.html) · River budgets and transport · 2026-12-27 · completed

The two separate paths agreed with the four-state junction within 5 × 10⁻¹³ m³/s at both tested time steps.

## Question

Can we compute the two paths independently without adding flow twice through the common lower river?

## Method

Compare both branches individually with an independent four-state network driven by the same signed, staggered triangular inputs. Use a linear ODE with both upstream storages feeding the third which then feeds the fourth. Check the solution and signed volume remaining in storage on a second implementation, both at a partial time and after recession. Include equal K, different K, step sizes 300 and 900 s, a missing pre-issue knot and an after-issue sentinel.

## Measured

Require discharge agreement to 1e-6 m³/s, maximum historical exterior residual below 0.001 m³ per interval and relative integrated synthetic closure to 1e-8. Require a reset through missing support, no use of later measurements, and no claim of actual measured storage.

## Results

The two separate paths agreed with the four-state junction within 5 × 10⁻¹³ m³/s at both tested time steps.

The net 13,500 m³ pulse closed including water left in storage. No historical interval exceeded 3.44 × 10⁻⁹ m³ of imbalance. One missing knot required a restart. Future observation changes left predictions identical.

## Physics

Independent integration verified signed linear superposition through the two common downstream reaches.

## Prediction

The synthetic calculation tests water accounting only.

## Decision

Keep the conservation and missing-data controls.

## Limitations

Unknown real water exchanges are outside this check.

## Reproduction

Use the attached field report for commands, revision, data requirements and cutoffs. Check the archived summaries offline. Full extraction requires the original files. Use the preserved historical snapshots for exact comparisons.

## Record history

- 2026-12-27 · Registered on December 27 before testing this question.
- 2026-12-27 · Results checked on 27 December UTC. Keep the conservation and missing-data controls.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/feather-storage-budget-20261227.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/feather-storage-budget-20261227.json)
