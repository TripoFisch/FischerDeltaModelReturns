# Can the channel model and the salt profile share the same moving water?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/stratification-feedback-20261229.html) · Bay and coastal interfaces · 2026-12-29 · completed

A linear adjustment lets the channel and the salt profile move the same water. Both Bay Point velocity and salt errors fell.

## Question

A one-way embedded profile helped Bay Point but used different velocities for momentum and salt. Does the benefit survive when both fields carry the same transport?

## Method

Drive the earlier two-half pressure and signed momentum equation with the previous simulated difference between the two vertical half means. Solve the resolved momentum profile as before. Before transporting salt, project its bottom and upper half means onto the coarse targets by a linear, zero-mean depth adjustment. Compare a piecewise constant correction in each half. Feed the corrected velocity back into the next resolved momentum solve and advect the vertical concentration anomaly with that velocity.

Test pressure and sampled thickness in the coarse solver separately. Keep the actual pressure median to position cells and the 4 and 30 ft sensors. Use twelve cells, 60 s and 300 s, and twenty-four at 60 s with the same stored Richardson constants and logarithmic drag. Evaluate the sampled velocities at the actual bin heights and the full column means as separate supports. Include a neutral sign control, spatial inversion, no flow, homogeneous tracer, nonnegative salt and exact half-volume checks.

Retain the one-way profile as a reference. Compare second-fortnight paired RMS and reversals at all stations. No upper-level assignment at CM31. Include adverse effects and any case where a better velocity coincides with an implausible salt difference.

## Measured

Require joint improvement over the original coupled control, credible consistency under refinement, no directional loss and no opposing-current false alarm increase before proposing operational validation. Exclude provisional methods from the public forecast.

## Results

Bay Point current RMS error fell from 5.70 to 5.28 cm/s and the vertical conductivity error from 2,821 to 2,304 µS/cm. The 24-cell version gave 5.32 and 2,293. A piecewise constant adjustment instead raised salt error to 3,254.

At Van Sickle summer current error fell from 5.33 to 3.69 cm/s. Ebb timing worsened from 4.66 to 5.04 minutes and simulated salt difference exceeded 10,000 µS/cm.

The largest half-mean discrepancy was below 1.2 × 10⁻¹⁶ m/s. The salt residual was below 4 × 10⁻¹² µS/cm. Retain the reported energy change and limiter counts.

## Physics

A zero-mean linear projection preserves the two transport targets. It changes the profile energy and does not ensure realistic longitudinal supply.

## Prediction

Strong Bay Point gains coexist with excess contrast at Van Sickle.

## Decision

Test a finite supply in the coupled column. Do not transfer the unrestricted version.

## Limitations

The imposed mean velocity is a reconstruction input. Only the departure and salt contrast are predictions. Reprojecting a vertical shape changes momentum and energy distribution. Track the size of that change.

A station hindcast cannot authorize an operational change. No deployment.

## Reproduction

Run quickcheck.py for the compact numerical audit, then use the linked replay guide for the complete computation. The input index records public sources and quality constraints. The guide distinguishes the commands that use public evidence alone.

## Record history

- 2026-12-29 · Registered hypotheses, calendar and acceptance rules before the calculation.
- 2026-12-29 · Test a finite supply in the coupled column. Do not transfer the unrestricted version.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/stratification-feedback-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/stratification-feedback-20261229.json)
