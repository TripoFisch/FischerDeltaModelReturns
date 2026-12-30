# Which measured quantities actually track overbank visibility?

Registered 2026-12-30T16:34:30.396001+00:00 on the 2.1.5 research tree.

Does first water in fields line up with single-channel velocity or with the level and area of the flood?

Keep all open years before 2020, with an explicit sensor split between the earlier matched Landsat 5 and 7 dates and Landsat 8. Only use earlier images if the legacy support gate is met. In each image, select the previously defined homogeneous shelf outside permanent mapped water. Split this area north and south of the combined road and railway. Compare simultaneous stage, discharge, and hydraulic energy against the share of visible shelf that is wet. Preserve alternate optical labels, missing mass and QA exclusions.

Use instantaneous state discharge as a diagnostic. Compute cross-sectional energy from the measured narrow-channel specific head at single-visit stages. Fit a monotone interpolator using other calendar years only. A separate kinetic indicator compares observed discharge with the flow that would give critical average depth in the section. Do not force a branch classification. Check direct survey locations and report clamping outside field support.

With the evaluation year excluded, fit the fraction inundated against each physical driver in turn using monotonic regression, one vote per eligible scene. Compare with training median, a static-dry shelf and an all-wet shelf when the 100 cubic metre per second indicator is exceeded. The old survey thresholds for paired conveyance are separate from the extent check.

Require one complete season for 2015–2019 transfer and at least two earlier seasons for sensor-transfer claims. Assess per-date absolute fraction error, the influence of the most favourable date, differences between sensors and dates with high-flow or low-flow support. A portable physical driver must lower mean absolute error on both optical masks relative to stage alone, without harm to moderate flow. Keep historical extrapolation explicit.

The imagery measures exposed surface water. The maximum or critical flow of the main channel is a descriptor of observed geometry, not an assertion of where the control is located. A monotone area fit is descriptive.
