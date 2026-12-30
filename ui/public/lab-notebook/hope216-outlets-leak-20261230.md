# Could river water leaking into the district disguise a steady removal?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/hope216-outlets-leak-20261230.html) · Bay-Delta water pathways · 2026-12-30 · completed

A falling river can partly explain the March shift through declining inward supply, but the true response remains unidentified.

## Question

Would a falling river reduce inward leakage enough to create the apparent March acceleration while leaving the two April losses nearly unchanged?

## Method

Use a constant gross withdrawal and one of three one-way supplies. Test linear flow across porous banks, a submerged opening proportional to the square root of excess head, and a higher spill threshold. For the latter, set the crest to the first internal image level and require upstream submergence above that crest and the pool. Include constant removal without supply. Use the hourly BEN archive for the external level, with a separate sensitivity at 0.30 m above and below. Never infer an actual structure or permit outward gravity if the receiver is higher.

Calculate interval-mean supply factors first along linear volume paths, then relax the internal stage independently between each pair of fitted endpoints. Bound missing external readings by that interval's observed range as an explicit conditional scenario. For each clock shift of minus one, zero and plus one hour, solve the smallest possible maximum discrepancy over all three intervals. Use nonnegative gross flows capped at the prior comparison scale of 780 cubic feet per second. Use both daily rain sources as whole-footprint inputs and no rain. Clip no net deficits and report imposed limits.

Use an exact minimax linear program, test analytic synthetic controls and re-evaluate primal solutions. Constrain unknown coefficients by nonnegativity. Report failures and parameter ambiguity. This is a retrospective mechanism test, never a transferable fitted local rule.

## Measured

Report minimum residual in cubic metres per second, the effect of relaxing the internal trajectory and dependence on relative boundary elevation. Exact agreement under independently adjustable intervals cannot demonstrate a realizable flow path.

## Results

Under linear storage change and primary airport rain the smallest worst mismatch without inward flow is 3.86 or 2.74 m³/s. A linear response to excess river head reduces it to 0.94 or zero.

Across 54 combinations of time, local level, weather and training half, 21 linear bank cases match all interval means. Neither the submerged opening nor the raised-threshold spill law matches all three on any linear volume path.

Relaxing the interior trajectory between its endpoint levels permits every linear bank case to match. Analytic and infeasible synthetic controls checked the optimizer and all returned solutions were checked against their constraints.

## Physics

External head can hide a steady removal behind changing inward water. Permitting arbitrary interior trajectories drastically weakens the inverse constraint.

## Prediction

The study compares historical development records and explicit sensitivity cases. Issued forecasts and competitor models were outside this test.

## Decision

Treat this as a mechanism to challenge on the next picture. Do not assign an inferred conductivity or inlet.

## Limitations

BEN measures the river remotely. Leakage, bank conductivity, spill crest, pump characteristics and actual tailwater are unknown. A stage surrogate does not pin a material property or confirm a reversal.

The optimizer can give each interval independent missing readings and internal positions. A feasible envelope does not demonstrate a realizable historical trajectory.

## Reproduction

Use the New Hope terrain, public weather and historical event inputs and the separate Twitchell meter files documented in the field guide. Keep raw observations outside the source tree. Pin the input versions and use the listed Python environment.

From the repository root run python -B tools/validation/hope216_outlets_20261230/verify216.py SURVEY_CACHE EVENT_CACHE with network access disabled. The verifier replays the unchanged controls and checks all study results.

## Record history

- 2026-12-30 · Registered 2026-12-30T18:38:21.961243+00:00 before examining new evidence.
- 2026-12-30 · Completed 2026-12-30T18:58:28.530350+00:00. The common offline replay verified the source and results against preserved inputs. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/hope216-outlets-leak-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/hope216-outlets-leak-20261230.json)
