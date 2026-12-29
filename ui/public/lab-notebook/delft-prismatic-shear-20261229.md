# Can vertical shear memory produce weak and strong intrusion without separate tuning?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delft-prismatic-shear-20261229.html) · Bay-Delta water pathways · 2026-12-29 · completed

Delayed shear and a vertical density correction improve the salt reach, but the calculation still misses how it changes with the tide and channel length.

## Question

A dispersion based on instantaneous speed may leave behind salt during reversal or lose stratified exchange at slack water.

## Method

Compare a conservative opposing shear flux from a salinity gradient and baroclinic pressure against a shear dispersion law with a finite, vertical eddy mixing time. Include a bounded, finite-displacement limit, hold mechanical parameters fixed, retain zero-buoyancy and steady flow controls, and test whether the sign and ordering of six perturbations agree with data.

## Measured

Independent physics check on a controlled laboratory experiment. Keep the reported geometry, forcing, detection conventions and measured support. Require stable mass and nonnegative state where the solver evolves water. Compare the initial settings before all adaptations. Preserve negative evidence. Do not transfer laboratory coefficients to the estuary or count laboratory observations as Bay field wins. No empirical fit on an evaluated case.

## Results

On 250 m cells, mean absolute maximum errors in km are 14.17 for the lateral memory response, 15.84 for the vertical approximation and 12.79 together. The last calculation has 11.76 km minimum error and 1.92 km excursion error. Both oscillation-only alternatives exceed 14 km on the maximum.

The combined scheme follows the measured maximum direction in all five changes in bed friction, all five depth and all five density changes, and all six flow changes. It matches only 1 of 7 changes in hydraulic length and 2 of 6 changes in tidal amplitude.

The combined error on maximum reach ranges from 12.48 to 12.89 km under mesh refinement. Reducing marine concentration to 70% gives 13.60. Halving or doubling the detection threshold gives 11.41 or 14.37. Computed salt stays within the imposed range.

## Physics

A realistic tidal excursion can coexist with a large error in background salt penetration. Instantaneous vertical profiles do not carry the evolving stratification.

## Prediction

The relative RMS discrepancy remains about 0.60 across 67 measured limits. The formula still lacks a strong process and fails two sensitivity series.

## Decision

Keep the combined approximation as a development reference. Examine resolved stratification and velocity memory separately.

## Limitations

The Delft report tabulates scale-model salt reach in prototype units. Only 32 of 35 distinct settings have a measured minimum. This is an idealized reconstruction. A carrier-flow check is separate from a laboratory salt score.

Delft appendix located before registration. Do not use measured salt limits to choose physical parameters. A sensitivity test on a known flume is a development experiment. Preserve untouched field and operational records.

## Reproduction

Use the study guide and pinned inputs. Preserve the case clocks, station exclusions and earlier controls. Recreate intermediate arrays in separate private scratch.

## Record history

- 2026-12-29 · Registered the method and acceptance tests before looking at its results.
- 2026-12-29 · Recorded the results and the decision. No deployed settings changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delft-prismatic-shear-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delft-prismatic-shear-20261229.json)
