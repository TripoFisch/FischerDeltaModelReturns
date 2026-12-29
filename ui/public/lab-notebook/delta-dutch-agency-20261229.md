# Do recent field listings change the Dutch Slough sample point?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-dutch-agency-20261229.html) · Bay-Delta water pathways · 2026-12-29 · completed

A newer Reclamation listing shifts the projected DSJ point upstream. Interpolating to that position leaves a substantial error.

## Question

Reclamation publishes a different position for DSJ than the older DWR listing. USGS also links those station identifiers in a bed survey.

## Method

Project the Reclamation listing to 274 and compare actual distance, location along reach, modeled velocity and sample bias to the agency and existing projections. Preserve exact flow and EC time labels and report end-point interpolation separately from a model observation. Do not choose by minimum error. Treat the field records as potentially shared.

## Measured

Independent physics check on a controlled laboratory experiment. Keep the reported geometry, forcing, detection conventions and measured support. Require stable mass and nonnegative state where the solver evolves water. Compare the initial settings before all adaptations. Preserve negative evidence. Do not transfer laboratory coefficients to the estuary or count laboratory observations as Bay field wins. No empirical fit on an evaluated case.

## Results

The projection puts the point at 55.95% along 274, about 316 m up the modeled line from the current sample and 79 m off its axis.

Using neighboring profile samples gives mean RMS errors of 192.68 µS/cm and 58.03 m³/s for conductivity and native discharge. Interpolating the two endpoints instead gives 187.82 and 58.45. Their corresponding controls are 199.80 and 58.94.

For the flow reconstructed from both faces the projected Reclamation result is 58.90 m³/s versus 59.76 at the original sample.

## Physics

The station listing justifies a sensitivity test. There is insufficient evidence that it locates a submerged sensor or selects the correct velocity profile.

## Prediction

An apparent conductivity improvement depends partly on the interpolation operator.

## Decision

Keep the original observations and sample position. Require a surveyed position and installation history before any migration.

## Limitations

No local point velocity was reconstructed from discharge. The archived hydraulic profile lacks that cross-sectional information. These are interpolated estimates, not a separate solver run.

Evidence identified in a targeted literature survey before registration. Test settings remain independent of any laboratory or field score. External inputs stay in private study scratch. Preserve existing regional and protected comparisons.

## Reproduction

Use the study guide and pinned inputs. Preserve the case clocks, station exclusions and earlier controls. Recreate intermediate arrays in separate private scratch.

## Record history

- 2026-12-29 · Registered the method and acceptance tests before looking at its results.
- 2026-12-29 · Recorded the results and the decision. No deployed settings changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-dutch-agency-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-dutch-agency-20261229.json)
