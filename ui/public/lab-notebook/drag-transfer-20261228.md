# Can quadratic resistance tame unusually fast currents?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/drag-transfer-20261228.html) · Bay-Delta river hydraulics · 2026-12-28 · completed

Quadratic damping passed all four New York speed tests.

## Question

Does speed-dependent damping protect slow currents better than scaling the whole exchange?

## Method

Use u/(1+k|u|), with k from pre-issue paired 48-hour kinetic energy by bisection. Abstain on insufficient support or no excess. Restore only the missing net to its direction in proportion to the remaining speeds.

## Measured

Use all four New York windows and the exact prism-transfer tests for speed, timing, sign and mean.

## Results

October RMSE fell from 0.250 to 0.181 and 0.169 to 0.147 m/s. December fell from 0.247 to 0.191 and 0.156 to 0.155 m/s.

Each paired MAE also improved. Mean, signs and crossing tests passed.

## Physics

An effective quadratic loss reduces faster currents more. Its coefficient is not a bed parameter.

## Prediction

All four checks passed on the same observation masks.

## Decision

Transfer the rule and refit only on the Delta history before each issue.

## Limitations

Tests a velocity observation method, not a fitted bed roughness.

Point velocities and signed discharge are different quantities.

## Reproduction

Follow reproduce.md in tools/validation/bay_tidal_reach_20261228. The receipts link the previous inputs, archived outputs and exact solver version.

## Record history

- 2026-12-28 · Registered before examining new results.
- 2026-12-28 · Completed locally on the research server after 2.1.3. Transfer the rule and refit only on the Delta history before each issue.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/drag-transfer-20261228.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/drag-transfer-20261228.json)
