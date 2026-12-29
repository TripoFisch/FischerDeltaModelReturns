# Where can a marsh store water without counting the same water twice?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/sherman-followup-geometry-20261229.html) · Sherman Lake marsh transport and passage · 2026-12-29 · completed

Only two of ten routes met both optical and elevation criteria. Each can hold a slow fringe without adding water to the lake.

## Question

Can we partition existing channel volume using independent map and elevation evidence, preserving every water ledger?

## Method

Reproduce the archived 10-channel Sherman Lake hydraulic inventory from the six unchanged water histories, retaining all five exterior faces and five internal junctions. Compare flow summaries, daily exchange and initial state against the existing records. Close single-precision rounding by minimum-norm correction subject to each reach’s volume change and all junction balances. Do not modify a water file.

Use both archived Sentinel classifications and the DWR 10 m elevation survey along the model axes. Flag reaches with less than 60% persistent positive classified water and a 90th percentile bed elevation above zero for seasonal-fringe tests. Use completely mapped 283 and 299 as no-fringe controls. Preserve any disagreement with bed or aerial appearance.

Partition the existing volume, never add a second lake. Compare one complete tidal excursion in modeled volume to its minimum on each issue, a persistent side fraction based on image interruptions limited by the modeled annual-span volume difference within each case, and a deliberately extreme unmasked variant. Retain all six dates independently. Use the min and max as a retrospective bracket only.

## Measured

Recover all earlier summary values and nonnegative wet volumes on all six dates. Require active volume above zero, closure better than 10⁻⁶ relative, no omitted link or changed non-negligible flow sign. Treat a mismatch as a support failure. The purpose of an image is to identify a type of reach, not hydraulic area.

## Results

On reaches 296 and 301 the water index stayed positive on 53.23% and 18.38% of the axis. Median terrain heights were −0.50 and +0.52 m. The entirely open controls 283 and 299 showed no optical interruption.

The ten reach inventories, five internal junctions and five exterior ports reproduced earlier flow, initial inventory and daily storage checks on all six dates. The correction used 1.98–2.13 parts per million of absolute face volume with zero significant sign flips. The largest residual was below 3 × 10⁻¹¹ m³ per step.

The dynamic fringe held up to 131,000–170,000 m³ on 296 and 248,000–324,000 m³ on 301 across the six cases. Mobile volume remained positive in every trial.

## Physics

Topography and optical interruptions support a storage sensitivity. The calculated volumes are scenarios inside the existing modeled inventory.

## Prediction

No passage observation, independent tide or matched forecast was scored.

## Decision

Keep these physical bounds for research. Preserve the full inventory and every connection. Do not change the operating geometry.

## Limitations

The reference vertical datum need not be shared by the grid and model. Only the morphology diagnosis uses the terrain. No color-derived slope, speed or salinity is inferred.

A station hindcast cannot authorize an operational change. No deployment.

## Reproduction

Run quickcheck.py for the compact numerical audit, then use the linked replay guide for the complete computation. The input index records hashes for the public donor files and six private water archives. The guide distinguishes the commands that use public evidence alone.

## Record history

- 2026-12-29 · Registered hypotheses, calendar and acceptance rules before the calculation.
- 2026-12-29 · Keep these physical bounds for research. Preserve the full inventory and every connection. Do not change the operating geometry.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/sherman-followup-geometry-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/sherman-followup-geometry-20261229.json)
