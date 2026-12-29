# Can the original outflow correction be recovered before adding waves?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/bayfvcom-balance-20261229.html) · Bay and coastal interfaces · 2026-12-29 · completed

The new pressure solver reproduced the existing zero-frequency outflow calculation and closed the mass, momentum and energy checks.

## Question

Does a rotating finite-element pressure solution reproduce the existing steady outflow in its exact potential-flow limit and conserve mass and power in a tide?

## Method

Build the native coarsened NOAA mesh under the existing Bay region settings. Keep its open-sea and Delta classifications. Use the package’s wet triangle gradients, positive-depth prism and transverse areas. Store surface displacement at nodes. Use one signed two-dimensional velocity per triangle. Treat triangles with two wet vertices as along-edge motion without Coriolis, as no transverse pressure difference can be resolved. Exclude storage in entirely unsupported slivers and report it explicitly. Check for disconnected wet patches and deny a forced crossing or target without a valid sea path.

Use the linearized depth-integrated pressure and continuity equations. Adopt the previous 0.020 Manning parameter, 0.5 m/s reference speed, 38 degrees north and gravity of 9.80665 m/s². For the main run impose a uniform outer elevation and an outgoing long-wave condition at the Delta cut. Use a pressure gradient linear in triangle coordinates and the adjoint divergence with the same wet volumes. Count work at the prescribed nodes, not at an arbitrary section. Repeat at zero rotation and reversed rotation. Add a blocked eastern end and 0.25 and 1.0 m/s reference speeds as stress tests. The triangular pressure solve is new. The wet geometry and potential-flow control come from the actual adapter.

Set frequency and rotation to zero and choose uniform drag so the velocity law reduces to minus the gradient of potential. Hold the existing open-sea potential at zero. Inject 1 m³/s over the Delta edges in proportion to wet area, sharing between wet boundary nodes exactly as in the native unit_outflow calculation. Compare velocity components at all wet nodes and the prescribed discharge reactions. Then introduce variable resistance alone, Coriolis of both signs and an unmodified physical stress. Compare velocity at fixed locations, relative pressure slope, net drainage and absolute dissipation at the same imposed discharge. Never interpret the arbitrary potential as a physical sea level.

On independent rectangular channels compare the standing and outgoing wave analytic solutions at two grid spacings. Check a dissipative closed end and a reference source discharge. Independently reconstruct all geometric and velocity terms for local and global continuity and power, including the moving sea boundary work. Verify the one-wet and two-wet corner behavior and possible disconnected pieces.

## Measured

In the potential-flow limit require agreement with the existing unit_outflow velocity to 10⁻⁵ of the maximum and net source within 10⁻⁶ m³/s. Require normalized residuals in active continuity, global mass, momentum, power and rotation below 10⁻⁷ on physical tides. Reject negative pressure work, unsupported surface storage or nonfinite solutions. Require under one percent harmonic error on the finer synthetic channel and no worsening on refinement. Depth averages at single points are diagnostics only.

## Results

At zero frequency the largest relative discrepancy in velocity was 3.51 × 10⁻⁸ on the repaired mesh. The unit-source residual was 3.05 × 10⁻¹³ m³/s.

Standing and outgoing wave RMS errors both dropped below one part per million on the finer synthetic test. A disconnected crossing was rejected. Partial-wet and two-wet-node cases retained their budgets.

All 1,008 retained frequency runs passed the 10⁻⁷ residual checks. Two complete uncorrected-grid treatments failed station placement and were omitted.

## Physics

The calculations use the native triangles and conserve pressure work across shared nodes. The steady response to 1,000 m³/s produced a maximum level scale of 4.80 cm with rotation. Real stratification, storm forcing and wetting are absent.

## Prediction

This verifies a numerical calculation. Its forecast performance needs a separate test against measured water levels and current vectors.

## Decision

Keep the rotating pressure prototype for historical research. Do not replace the deployed outflow calculation.

## Limitations

Flux continuity in the weak finite-element equations is different from integrating an averaged nodal velocity back across each land edge. Neither property by itself validates tidal amplitude in the real Bay. A stationary correction supplies no observational forecast.

A physical model test cannot authorize an operational change. No deployment.

## Reproduction

Run quickcheck.py for the compact numerical audit, then use the linked replay guide for the complete computation. The input index distinguishes historical publications, station files and code identities.

## Record history

- 2026-12-29 · Registered hypotheses, calendar and acceptance rules before the calculation.
- 2026-12-29 · Keep the rotating pressure prototype for historical research. Do not replace the deployed outflow calculation.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/bayfvcom-balance-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/bayfvcom-balance-20261229.json)
