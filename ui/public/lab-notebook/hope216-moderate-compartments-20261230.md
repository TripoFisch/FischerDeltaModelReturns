# Which measured quantities actually track overbank visibility?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/hope216-moderate-compartments-20261230.html) · Bay-Delta water pathways · 2026-12-30 · completed

Measured stage described the wet fraction at least as well as the section-derived predictors.

## Question

Does first water in fields line up with single-channel velocity or with the level and area of the flood?

## Method

Keep all open years before 2020, with an explicit sensor split between the earlier matched Landsat 5 and 7 dates and Landsat 8. Only use earlier images if the legacy support gate is met. In each image, select the previously defined homogeneous shelf outside permanent mapped water. Split this area north and south of the combined road and railway. Compare simultaneous stage, discharge, and hydraulic energy against the share of visible shelf that is wet. Preserve alternate optical labels, missing mass and QA exclusions.

Use instantaneous state discharge as a diagnostic. Compute cross-sectional energy from the measured narrow-channel specific head at single-visit stages. Fit a monotone interpolator using other calendar years only. A separate kinetic indicator compares observed discharge with the flow that would give critical average depth in the section. Do not force a branch classification. Check direct survey locations and report clamping outside field support.

With the evaluation year excluded, fit the fraction inundated against each physical driver in turn using monotonic regression, one vote per eligible scene. Compare with training median, a static-dry shelf and an all-wet shelf when the 100 cubic metre per second indicator is exceeded. The old survey thresholds for paired conveyance are separate from the extent check.

## Measured

Require one complete season for 2015–2019 transfer and at least two earlier seasons for sensor-transfer claims. Assess per-date absolute fraction error, the influence of the most favourable date, differences between sensors and dates with high-flow or low-flow support. A portable physical driver must lower mean absolute error on both optical masks relative to stage alone, without harm to moderate flow. Keep historical extrapolation explicit.

## Results

The common shelf had 38 usable primary observations and 32 alternate optical comparisons. Stage missed the wet fraction by 4.96 percentage points on average. Discharge gave 5.02, energy 5.20 and flowing area 5.36.

For six moderate primary cases, stage missed by 4.13 points against 25.90 for a hard cutoff. The alternate label gave 8.91 points versus 26.94.

No field-derived alternative satisfied all the tests against stage.

## Physics

The first spread of water over a shelf can track observed level independently of whether the main section carries fast flow.

## Prediction

The study uses observed conditions or field sections to test a mechanism. It does not measure an issued forecast or performance against a competitor.

## Decision

Carry the continuous stage estimate into placement tests. Avoid using the nominal discharge switch as a physical overflow threshold.

## Limitations

The imagery measures exposed surface water. The maximum or critical flow of the main channel is a descriptor of observed geometry, not an assertion of where the control is located. A monotone area fit is descriptive.

A correct average fraction cannot tell which patches wet first. Changing visibility can alter the measured fraction.

## Reproduction

Use the Woodland archive and earlier Woodland inputs described in the field guide. Keep raw observations outside the source tree. Pin the input versions and use the listed Python environment.

From the repository root run python -B tools/validation/hope216_moderate_20261230/verify216.py STUDY_CACHE EARLIER_ROOT MODERATE_CACHE with network access disabled. The verifier replays the unchanged controls and checks all study results.

## Record history

- 2026-12-30 · Registered 2026-12-30T16:34:30.396001+00:00 before examining new evidence.
- 2026-12-30 · Completed 2026-12-30T16:57:25.398833+00:00. The common offline replay verified the source and results against preserved inputs. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/hope216-moderate-compartments-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/hope216-moderate-compartments-20261230.json)
