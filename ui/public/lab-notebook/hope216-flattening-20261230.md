# Can older floods recover a missing range of bank activation levels?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/hope216-flattening-20261230.html) · Bay-Delta water pathways · 2026-12-30 · completed

Learned opening heights reduce wetting errors, but interpreting them as elevations would alter storage by millions of cubic metres.

## Question

When one survey height covers most of a floodway, do earlier wet and dry visits reveal where different water levels actually activate the ground?

## Method

Keep the same Woodland scenes, matched stage values and 10 m survey medians. Define the unresolved area as samples rounding to 3.89 m, the documented plateau. Retain the surveyed controls, static polygon, the single offset learned from other winters, and a fixed mask at every pixel wetted on more than half its earlier clear views. For 2023, the other two winters are strictly earlier. Reverse calendar folds are explanatory only.

On each eligible 30 m footprint use other winters only and require at least three clear observations. Consider the midpoint between each adjacent training stage plus endpoint sentinels 1 cm below and above and the original 3.89 m. Select the wet-above threshold minimizing dry and wet disagreements, breaking ties toward the original plateau. Keep the original where measurements are inadequate. Apply only to flattened 10 m samples in the footprint. Compare direct occupancy with connected paths, a three by three median of thresholds and secondary NHD source polygons.

Treat fitted numbers as activation levels, never as bathymetry. Force surveyed barriers closed and test a no-new-path condition above each connected seed. Compare stage conservation, whether non-flat masks change indirectly, unsupported extrapolations and flood and dry limits. Shift predicted levels by plus and minus 12 cm independently of the training labels.

## Measured

Require fewer QA errors than original connected, static and learned scalar-offset tests for every excluded winter, fewer in the strictly forward 2023 case on matched spectral support and no aggregate harm at high or low flows. Analyze fails and bilateral uncertainty. Report learned span and nonphysical barrier or volume effects. No release decision can follow without another site and actual volumes.

## Results

Keeping original geometry outside the plateau, the routed thresholds reduced pooled disagreement to 12.65% from 18.79%. A three-by-three median gave 12.89%. Without routing the fitted result missed 17.38%.

For 2023, the routed fit missed 15.39%, worse than the single learned offset at 13.95%. High-flow errors rose from 8.55% to 12.88%.

A trial interpretation of fitted thresholds as bed elevations implied changes as large as about 5.1 million cubic metres. The independent flood-fill cross-check matched route access.

## Physics

The fitted heights represent an observed tendency to be visibly wet. They entangle soil state, vegetation, impoundment and terrain.

## Prediction

Error on other winters is a spatial transfer check. The algorithm was deliberately restricted to the flattened part of the survey.

## Decision

Reject learned terrain. Keep these thresholds only as an explicit comparison for a placement method that leaves storage intact.

## Limitations

Water stage, topography, shadow, haze, local roughness and stored water co-vary. A useful activation threshold is not a recovered ground survey. Temporal overlap among scenes limits effective sample size.

Some training pixels have contradictory wet labels or multiple equally good thresholds. A fitted map does not recover submerged channel geometry.

## Reproduction

Use the Woodland archive and earlier Woodland inputs described in the field guide. Keep raw observations outside the source tree. Pin the input versions and use the listed Python environment.

From the repository root run python -B tools/validation/hope216_margin_20261230/verify216.py STUDY_CACHE EARLIER_ROOT with network access disabled. The verifier replays the unchanged controls and checks all study results.

## Record history

- 2026-12-30 · Registered 2026-12-30T15:56:00.075294+00:00 before examining new evidence.
- 2026-12-30 · Completed 2026-12-30T16:21:14.933261+00:00. The common offline replay verified the source and results against preserved inputs. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/hope216-flattening-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/hope216-flattening-20261230.json)
