# Can the channel model and the salt profile share the same moving water?

A one-way embedded profile helped Bay Point but used different velocities for momentum and salt. Does the benefit survive when both fields carry the same transport?

## Design

Drive the earlier two-half pressure and signed momentum equation with the previous simulated difference between the two vertical half means. Solve the resolved momentum profile as before. Before transporting salt, project its bottom and upper half means onto the coarse targets by a linear, zero-mean depth adjustment. Compare a piecewise constant correction in each half. Feed the corrected velocity back into the next resolved momentum solve and advect the vertical concentration anomaly with that velocity.

Test pressure and sampled thickness in the coarse solver separately. Keep the actual pressure median to position cells and the 4 and 30 ft sensors. Use twelve cells, 60 s and 300 s, and twenty-four at 60 s with the same stored Richardson constants and logarithmic drag. Evaluate the sampled velocities at the actual bin heights and the full column means as separate supports. Include a neutral sign control, spatial inversion, no flow, homogeneous tracer, nonnegative salt and exact half-volume checks.

Retain the one-way profile as a reference. Compare second-fortnight paired RMS and reversals at all stations. No upper-level assignment at CM31. Include adverse effects and any case where a better velocity coincides with an implausible salt difference.

## Evidence and decision

Require joint improvement over the original coupled control, credible consistency under refinement, no directional loss and no opposing-current false alarm increase before proposing operational validation. Exclude provisional methods from the public forecast.

## Calendar and protection

Source 419b6536f7ec3e92729cb34c844d877c11405913. Days 1–28 UTC in August 2021, January 2022 and August 2022 only. Two preceding days of conductivity allowed. No new queries, no 2023 or May, June or September 2022 measurements, protected salinity, gate tests, forecast or deployment. These are known retrospective campaigns.

## Limits

The imposed mean velocity is a reconstruction input. Only the departure and salt contrast are predictions. Reprojecting a vertical shape changes momentum and energy distribution. Track the size of that change.
