# Where does the extra freshwater flow sit in the water column?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/bay-increment-height-20261231.html) · Forecast verification · 2026-12-31 · completed

Separate the additional velocity needed for the Bay’s water balance from the original carrier. Compare uniform, surface, deeper return and mixing-dependent distributions without changing the total flow.

## Question

Does distributing only the correction to the water budget over depth improve measured velocities while retaining the same net outflow?

## Method

Start from the paired source and repaired historical volume transport already frozen in bay-current-layers. Repeat the earlier nearest-node default-bin comparison on the previous two-hour time grid, from 20 June through 16 December 2026. Compare the raw and repaired versions using the same normalized logarithmic shape with 1 mm roughness. Profile only the velocity difference needed for the water budget. Do not change any archived depth average. Do not use discharge error or current-meter data to choose a profile.

Write y for fractional height above the bed. Test four competing shapes for a unit depth-mean increment. Uniform pressure forcing gives 1. A surface-weighted correction for lighter water gives 2y. A return flow concentrated away from both bed and surface gives 12y(1−y)². Finally use the original logarithmic shape near unresolved mixing and the surface shape in weak mixing. In this variant apply the same integrated drag coefficient as the previous study, use u-star = sqrt(Cd) times the magnitude of the raw current, and estimate a mixing time as H/(0.4 u-star). Weight the surface shape by exp(−7200 seconds divided by the mixing time). If the carrier is stationary the increment stays surface weighted. This is a limiting test of vertical diffusion over one sample interval and does not estimate stratification. Evaluate both the earlier default bin and all usable bins. The Martinez bins span range at one height, so score the default there and keep only sideways sensitivity elsewhere in that record. Never call its range a vertical profile.

Use the actual deployment vertical reference and the same water-level anomaly and warm-up as the original test. Require analytical normalization and independent numerical integration of every profile to within 1e−6 of its depth mean. Check support, record retained pairs and compare both time halves, flood, ebb, slack and turns. Compare every model with the reconstructed Sturgeon log fit and raw historical NOAA log fit, using the established paired block intervals. Require both northern default errors to improve over the Sturgeon log fit in both halves, no Oakland default error over 5% worse, and no increase of more than 5% in the equal-bin RMS of any vertical deployment. Report deficits relative to the raw historical source, even if the geometry gate passes. Never promote on this previously used sample.

## Measured

Vector RMS errors in cm/s by deployment, bin and tidal phase against measured currents.

Deviation from the prescribed water transport and support at each sensor.

## Results

All four distributions retained the mean correction. The largest quadrature discrepancy from a unit mean was below 7 × 10⁻¹³. The unmodified control matched the previous comparison.

A depth-independent increment reduced default-bin RMS at Martinez from 24.091 to 24.025 cm/s over 2,066 pairs. At Southampton the result fell from 14.151 to 14.092 over 1,717. Both time halves improved. At Oakland Outer and Inner changes were less than 0.006 cm/s. These are small relative to other uncertainties.

The Southampton average across all vertical bins rose from 15.728 to 15.735. The default-bin errors with the uncorrected, coarsened source and identical logarithmic sampling remained smaller at all four sites. The new approach still trailed it by 0.399 cm/s at Martinez and 1.117 at Southampton.

The two surface approaches worsened both northern bins. The lower return distribution also worsened both. The uniform increment alone passed the registered research screen.

## Physics

Applying the same velocity increment through depth is compatible with the barotropic pressure solution. Applying the velocity profile to the entire corrected column instead scales up part of this transport at upper instruments. The meter differences do not identify the true profile.

## Prediction

The progress is small and comes from retrospective controls. Uniform addition was better at both northern default bins but did not recover the historical source accuracy.

## Decision

Advance only the uniform increment to a separately sealed comparison of issued currents and the original NOAA forecast inputs. Preserve the carrier, water volumes and deployed forecast.

## Limitations

Historical spatially coarsened fields, not true station forecasts. The log profile uses the earlier sampling geometry.

A pressure repair for unresolved flux in the archived mesh does not necessarily represent a real river jet. The alternatives are hypotheses, not observed profiles.

## Reproduction

Use the earlier bay-current-layers environment, including its current-meter and exchange Python directories. Run height.py LAYERS_CACHE/vectors.npz NEW_JSON. The inputs must match the archive, controls, metadata and time grid identified by that experiment.

## Record history

- 2026-12-31 · Recorded the comparison, prior inputs and decision criteria before evaluating outcomes.
- 2026-12-31 · Closed the historical sensitivity before designing the next forward comparison.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/bay-increment-height-20261231.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/bay-increment-height-20261231.json)
