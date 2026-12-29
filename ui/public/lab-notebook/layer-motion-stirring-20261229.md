# Does timing of bed stirring matter when we keep the full tide’s speed scale?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/layer-motion-stirring-20261229.html) · Bay-Delta water pathways · 2026-12-29 · completed

Restoring the full tide’s speed scale removed much of the damage caused by using the lower current directly. The inland salt limit still moved too far from the measurements.

## Question

Using the absolute lower velocity with a bulk resistance scale strongly increased the flume errors. Does changing only when stirring acts help if the same volume continues to flow?

## Method

Use the 35 Delft cases, unchanged moving memory control 14 and density control 6 at 250 and 500 m. Restore the earlier linear bed sink in all treatments. In a periodic tide, use the preceding completed tide to scale the bottom velocity forcing of turbulence so that its root mean square matches the bulk current (20). Repeat with a layer-averaged root mean square velocity proxy (21). In a third treatment preserve the bulk speed pattern but shift it to the bottom-current phase using the difference of first harmonic arguments in the preceding tide (22). Interpolate by time, never by concentrations. On the first tide or where the phase is undefined keep the original control. Preserve the vertical viscosity law, salt and prescribed water.

## Measured

Retain all numerical failures and unsettled runs and the original resolution tests and mass limits. Verify the normalized forcing and signed phase shift on analytic synthetic signals. Require better maximum, retreat and swing errors on both grids versus control 6, no added unsettled cases, inspect mode 14. Use all 35 maxima and 32 retreat and travel distances with the same threshold in prototype kilometres.

## Results

All 210 simulations ran. Rescaling bottom stirring settled in 33 of 35 cases per grid. The two other variants settled in all 35. The largest salt residual was 2.73 × 10⁻⁹ or less. Salinity fractions remained in [0, 1].

At 250 m the normalized bottom speed gave errors of 5.43, 3.65 and 3.47 km for maximum penetration, retreat and swing. Normalizing the layer root mean square gave 4.08, 2.70 and 2.59 km. Shifting only the bulk phase gave 3.23, 3.00 and 2.79 km. The earlier moving control with memory gave 3.19, 2.76 and 2.47 km.

On the coarser grid the maximum errors were 5.23, 3.83 and 3.08 km versus the density control at 1.96 km. The layer speed measure improved swing in 22 of 32 tests on the fine grid against that density control and only 6 against the previous moving control.

## Physics

The strength of the mixing source accounted for much of the earlier failure. Shifting timing alone was insufficient.

## Prediction

The physical model did not support any replacement across all three distances and both resolutions.

## Decision

Reject these three substitutions as general rules. Keep timing and speed strength separate in the field comparisons.

## Limitations

Every normalization uses the last complete periodic cycle. This compares repeated laboratory tides. Equivalent prototype distances are not estimates of error in the Bay.

This is a periodic laboratory test. Cyclic access to the prescribed hydraulic tide and a previous full velocity history is valid here. It would require a different causal implementation before application to a nonperiodic field tide. Matching a speed norm does not fix all sources and sinks of mechanical energy. No Bay setting is inferred.

## Reproduction

Use the study guide and pinned inputs. Preserve the case clocks, station exclusions and earlier controls. Recreate intermediate arrays in separate private scratch.

## Record history

- 2026-12-29 · Registered the method and acceptance tests before looking at its results.
- 2026-12-29 · Recorded the results and the decision. No deployed settings changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/layer-motion-stirring-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/layer-motion-stirring-20261229.json)
