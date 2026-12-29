# Is the Roaring River sample on the same side of the gates as the model?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/montezuma-gate-bank-20261229.html) · Suisun Marsh · 2026-12-29 · completed

Sampling conductivity on the marsh side of the gates helped slightly, but that side’s water level matched the gauge worse when the gates closed. Leave the operational gauge unchanged.

## Question

A station on one side of a gate can sample different salt from the other side. Does independent stage evidence support changing the observation location?

## Method

Use the aerial view and dashboard coordinates to fix symmetric sampling distances on either side of the structure. Compare stage changes and conductivity against the original and retrospective simulations.

## Measured

Compare de-meaned and first-difference stage errors at the gauge, with the open case as a negative control. Keep the original location in the full Delta benchmark.

## Results

Across six starts the opposite point reduced Roaring River conductivity RMSE from 1,283 to 1,276 µS/cm. With both gate mode and available openings reconstructed the corresponding reduction was 1,246 to 1,228 µS/cm.

The corrected de-meaned water-level error grew from 0.385 to 0.447 feet. In the tidal August and November 2 windows during simulated closure the error grew from 0.367 to 0.560 feet. Quarter-hour change error grew from 0.087 to 0.109 feet. The full logged reconstruction also worsened both closed-gate comparisons.

With gates open in the October 3 reference window the difference was small, from 0.276 to 0.265 feet. Correcting the comparison clock kept the overall result mixed.

## Physics

The historical field description supports a downstream location. A sensor near a closed gate may measure a different side, structure or local pressure from the mixed channel. The water-level evidence does not resolve which intake the modern record represents.

## Prediction

Only the sampled value changed. No independent forecast benefit has been demonstrated.

## Decision

Retain the present public sample. Continue checking where and how the gauge reads, including the unblended downstream-cell test.

## Limitations

The gauge mast does not identify its intake. Prior issue history and physical quantities must not be edited for a better test score.

## Reproduction

Run the original gate schedules, then followup.py sides and recheck.py replay. See the replay guide and source-label check.

## Record history

- 2026-12-29 · Registered before inspecting the new numerical results.
- 2026-12-29 · Compared the same model trajectories on both sides and preserved both observation-clock interpretations.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/montezuma-gate-bank-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/montezuma-gate-bank-20261229.json)
