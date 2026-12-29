# Did the tide leave its earlier range near Cape Henlopen?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/energy-flux-envelope-20261229.html) · Bay-Delta water pathways · 2026-12-29 · completed

All 3,361 current observations off Cape Henlopen fell inside the earlier speed envelope. Limiting extrapolation could not repair that loss.

## Question

Are isolated losses at a cape due to extrapolating a nonlinear turning force or to broader changes in observed current?

## Method

Within each tidal fit and only from past observations, measure the largest Euclidean norm of the resolved horizontal mean current in the tide basis. Beyond that support continue the cubic turning force linearly by fixing the squared speed multiplier at the earlier maximum. Separately test a smooth saturation that divides that force by one plus squared speed divided by the historical squared maximum. Fit and predict with the same law. Report Cape Henlopen and the other stations, including within and beyond the earlier range and errors before and after removing each day’s mean. Compare the original signed turn, joint and interaction fits and a last-reading hold when available.

## Measured

Advance to an independent test only if the equal-site axial RMS error falls in all groups against both joint and the signed control, no station exceeds a 5% loss against joint, the mean full-vector and day 14 errors do not worsen, and the Cape Henlopen loss disappears. Treat decomposition using later daily means only as diagnosis, never as a prediction. Keep opposing calls and uncertainty separate.

## Results

At the Cape the joint fit missed by 9.75 cm/s, signed turning by 10.26 and the clipped term by 10.26. Smooth saturation reached 10.14 and the daily interaction reached 9.93. Holding the last reading missed by 86.44 cm/s.

The RMS error in the daily mean rose from 4.10 to 4.93 cm/s with signed turning. The remaining error rose from 8.85 to 9.00 cm/s. The daily term explains about three quarters of the added squared error.

Smooth saturation limited the worst deterioration against joint to 4.05%. In the six latest non-Bay instruments its final-day error was 10.60 cm/s against 10.37 for joint.

## Physics

The problem occurred inside the previous range of the modeled mean speed. This rules out excess speed alone as an explanation, while the daily component merits a separate test.

## Prediction

The clip barely moved average errors. Smooth attenuation reduced the Cape loss without removing it.

## Decision

Reject the speed limit as the solution. Test the mean response using predicted velocities only.

## Limitations

Reopen the same thirty six-minute NOAA survey instruments from the four previously examined groups. This is development only. Retain the two-layer orientation, raw units and tidal clocks. Forecast only with 28 days before each historical issue and test 14 days. Simulated launch assumes archived observations available immediately. Exclude missing readings in pairs. Reject unsupported cases below 80% history or target and require the last seven training days at 80%. No matched two-layer DSM2 forecast, no new experimental holdout, no evidence about performance with future weather or about any discharge or salinity model.

## Reproduction

Use the study guide and pinned inputs. Preserve the case clocks, station exclusions and earlier controls. Recreate intermediate arrays in separate private scratch.

## Record history

- 2026-12-29 · Registered the method and acceptance tests before looking at its results.
- 2026-12-29 · Recorded the results and the decision. No deployed settings changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/energy-flux-envelope-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/energy-flux-envelope-20261229.json)
