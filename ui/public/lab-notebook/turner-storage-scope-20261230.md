# Are isolated pressure jumps coming from sections where a slow-water equation does not apply?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/turner-storage-scope-20261230.html) · Whole-system quality assessment · 2026-12-30 · completed

Two modeled connections to the Cosumnes accounted for the largest pressure changes. Keeping their original storage removed those jumps but left Turner Cut reversing too soon.

## Question

Where do the unexpectedly large head perturbations arise, and does a physical domain restriction remove them?

## Method

Use the identical open development set and five-minute state checks as in the previous storage study. Identify the first largest absolute correction per replay with its adjacent channel IDs, original hydraulic geometry and Froude number. Do not choose channels using the gauge errors.

Compare two predefined restrictions against the unchanged all-channel storage diagnostic. The first keeps only numeric channels where both section end speed proxies remain subcritical on every reviewed step, using area and hydraulic depth from the original hydraulic geometry. Require the same for all directly attached channels as a second conservative sensitivity. Restore the original storage relation elsewhere. Do not omit flows or remove nodes.

Compare peak absolute head and fraction of steps with corrections above 0.10 m, a diagnostic scale roughly equal to the original Turner stage error. Report pressure, momentum and mass checks, gauge RMSE, timing, and the unchanged passage and neighbor guards. Flag larger corrections as outside the small-perturbation interpretation. Do not promote either diagnostic mask.

## Measured

Head peaks and persistence, excluded channels, common station scores, residuals and sign errors.

## Results

All seven unrestricted peaks for each storage law were on the two linked Cosumnes reaches. For the distributed law without added shear, 10,569 of 28,176 five-minute steps had a peak above 10 cm. The dynamic filling law exceeded 10 cm on 24 steps.

Keeping the original relation on those two reaches brought the largest changes down from 1.309 to 0.051 m and from 0.244 to 0.016 m. Neither study-only screen disconnected a single reach.

Under the direct screen, distributing storage worsened Turner flow RMSE from 43.328 to 43.386 cubic metres per second, losing every start. The dynamic law reached 43.293, winning all seven. Restoring a third, adjacent reach had little effect. Every alternative missed the rising direction on 145 of 278 readings.

## Physics

The two Cosumnes links lack numeric tidal channel identifiers. That metadata selects them under this diagnostic. It does not establish an actual transition to supercritical flow. No real river was removed.

## Prediction

These are development replays with historical inputs. The test does not establish a new forecast or competitor score.

## Decision

Reject both rules for live routing. Preserve this example of a network calculation that appears beneficial at the gauge while violating the small-correction assumption elsewhere.

## Limitations

A diagnostic screen computed over a replay is noncausal. Hydraulic mean areas cannot establish actual instantaneous flow regime. No protected data or forecasting claims.

## Reproduction

Use the derivation and repeat commands under tools/validation/turner_routes_20261230/README.md. The standard-library reviewer can recreate the table from the saved summaries.

## Record history

- 2026-12-30 · Recorded controls, acceptance criteria and exclusions before inspecting the new test results.
- 2026-12-30 · Repeated both masks and both shear choices with identical output on seven starts. The first command stopped before solving because its folder variable was missing, then ran with explicit paths.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/turner-storage-scope-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/turner-storage-scope-20261230.json)
