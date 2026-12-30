# Does the current meter also point to an hour of offset in the stage record?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-heat-turner-rating-20261230.html) · Bay-Delta water pathways · 2026-12-30 · completed

A check using only the Turner instruments supports the one-hour level discrepancy before November. The two November checks both favor the published times.

## Question

Can the stage dependence of measured discharge and velocity identify a stage-only timing mismatch without using modeled water?

## Method

Use measured speed and stage to estimate reported discharge. Fit the velocity, stage and their product with an intercept on the two November periods. Apply those same coefficients to each earlier period, then use each November period separately to check the other.

Compare the published stage time with readings labeled 30 and 60 minutes earlier or later and a velocity-only estimate. Keep all discharge and velocity times fixed. Use identical observation support for every comparison.

## Measured

All seven periods had at least 75 percent coverage. The fitted interaction was positive, as expected when a rising level increases the effective channel area. The early-period retrospective comparison does not use the modeled tide.

## Results

Taking the stage labeled one hour earlier improved all five pre-November periods against unchanged timing, the other time alternatives and velocity alone. Mean discharge RMS discrepancy fell from 3.447 to 3.107 cubic metres per second.

On October 18 it fell from 2.676 to 2.313 cubic metres per second. Velocity alone gave 2.841. Unchanged timing gave the smallest error on both November checks.

## Physics

A velocity-index discharge often depends on stage through the wetted section. A wrong stage clock can spoil that relation even when velocity and flow agree.

## Prediction

This diagnostic uses later data to check instrument consistency. It cannot evaluate forecast skill.

## Decision

Flag the pre-November stage clock for confirmation against operator records. Do not change the original flow, temperature or level observations.

## Limitations

Reported discharge may itself be computed using velocity and water level. This checks internal consistency, not independent accuracy. The station history reports a flow operator transfer to USBR in December 2025. The retained listings do not verify the 2026 clock for each sensor.

## Reproduction

Run review_gauge.py in the evidence folder to check scores and controls without private measurements. README.md describes how to rerun the measurements with the original private archives.

## Record history

- 2026-12-30 · Registered the question and comparison rules before examining the new evidence.
- 2026-12-30 · A measured-only check supported the stage timing warning. Absolute timing remains unverified.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-heat-turner-rating-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-heat-turner-rating-20261230.json)
