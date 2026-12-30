# Can branch geometry predict the flood split and water level?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-flood-conveyance-20261230.html) · Bay-Delta water pathways · 2026-12-30 · completed

Reconstructing separate submerged strips nearly halved overflow error on seven flood surveys. The same geometry failed to predict ordinary water levels.

## Question

When a season is left out, can physical wet widths and depths recover both Woodland branches and transfer to the ten earlier station levels?

## Method

Use only the measured total at prediction. Compare constant-width and distributed-bed reconstructions, branch-specific and common effective resistance and frozen rating controls. Invert summed conveyance, conserving total flow.

## Measured

Measure withheld component flow, stage, area and width and check earlier intermediate stages separately. Include agency ratings, offsets and nonclosure.

## Results

With one whole water year omitted at a time, mean absolute error in each branch fell from 22.78 m³/s under the earlier two-channel law to 11.64 with smooth strips, 13.07 with sparse strips and 13.34 with rectangles. The affine and constant-share controls missed by 30.36 and 204.95 m³/s.

The smooth reconstruction reduced split error in all four tested seasons, including 18.61 to 5.68 m³/s on the three Good or Fair pairs. Across all seven, level error increased from 7.44 to 11.1 cm. The 2019 level error rose from 6.1 to 18.6 cm.

For the four earlier high-flow visits, stage error fell from 40.8 cm under the earlier joined curve to 13.2 cm with smooth strips. For the four earlier low flows the error grew from 17.3 cm to 2.25 m. Forcing a common resistance multiplier missed branch flow by 107.06 m³/s. Using mean channel depth produced downward jumps and failed the inversion check.

## Physics

Integrating conveyance over depth strips preserves increased transport when new shallow ground gets wet. Flood measurements alone do not determine the bed under ordinary water levels. A common effective resistance coefficient cannot represent the two observed paths in this test.

## Prediction

Development diagnostic with observed hydraulic inputs. No forecast, independent production benchmark or competitor was scored.

## Decision

Keep the separate hydraulic paths for further tests. Reject the stand-alone flood fit at ordinary levels and test a lower-channel connection separately.

## Limitations

This is a split conditional on the observed total flow, with four Poor ratings among seven flood pairs. Only three pairs have matching offsets. The fitted strip elevations are inferred coordinates relative to the gauge and can place small amounts of width implausibly deep.

The earlier ten visits independently measure total section properties, with no earlier paired branch discharge. Width and area sums for offset sections remain descriptive, not a survey of one line.

## Reproduction

Use the offline steps in tools/validation/delta_flood_sections_20261230/README.md. The replay requires the previously checked Woodland source responses and one-metre terrain cache. Six numerical reports were reproduced byte for byte.

## Record history

- 2026-12-30 · Registered before inspecting submerged section or conveyance outcomes.
- 2026-12-30 · Completed the registered comparison and repeated the offline checks. All six result files reproduced. No operational configuration or issued forecast changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-flood-conveyance-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-flood-conveyance-20261230.json)
