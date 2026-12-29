# Can the original outflow correction be recovered before adding waves?

Does a rotating finite-element pressure solution reproduce the existing steady outflow in its exact potential-flow limit and conserve mass and power in a tide?

## Design

Build the native coarsened NOAA mesh under the existing Bay region settings. Keep its open-sea and Delta classifications. Use the package’s wet triangle gradients, positive-depth prism and transverse areas. Store surface displacement at nodes. Use one signed two-dimensional velocity per triangle. Treat triangles with two wet vertices as along-edge motion without Coriolis, as no transverse pressure difference can be resolved. Exclude storage in entirely unsupported slivers and report it explicitly. Check for disconnected wet patches and deny a forced crossing or target without a valid sea path.

Use the linearized depth-integrated pressure and continuity equations. Adopt the previous 0.020 Manning parameter, 0.5 m/s reference speed, 38 degrees north and gravity of 9.80665 m/s². For the main run impose a uniform outer elevation and an outgoing long-wave condition at the Delta cut. Use a pressure gradient linear in triangle coordinates and the adjoint divergence with the same wet volumes. Count work at the prescribed nodes, not at an arbitrary section. Repeat at zero rotation and reversed rotation. Add a blocked eastern end and 0.25 and 1.0 m/s reference speeds as stress tests. The triangular pressure solve is new. The wet geometry and potential-flow control come from the actual adapter.

Set frequency and rotation to zero and choose uniform drag so the velocity law reduces to minus the gradient of potential. Hold the existing open-sea potential at zero. Inject 1 m³/s over the Delta edges in proportion to wet area, sharing between wet boundary nodes exactly as in the native unit_outflow calculation. Compare velocity components at all wet nodes and the prescribed discharge reactions. Then introduce variable resistance alone, Coriolis of both signs and an unmodified physical stress. Compare velocity at fixed locations, relative pressure slope, net drainage and absolute dissipation at the same imposed discharge. Never interpret the arbitrary potential as a physical sea level.

On independent rectangular channels compare the standing and outgoing wave analytic solutions at two grid spacings. Check a dissipative closed end and a reference source discharge. Independently reconstruct all geometric and velocity terms for local and global continuity and power, including the moving sea boundary work. Verify the one-wet and two-wet corner behavior and possible disconnected pieces.

## Evidence and decision

In the potential-flow limit require agreement with the existing unit_outflow velocity to 10⁻⁵ of the maximum and net source within 10⁻⁶ m³/s. Require normalized residuals in active continuity, global mass, momentum, power and rotation below 10⁻⁷ on physical tides. Reject negative pressure work, unsupported surface storage or nonfinite solutions. Require under one percent harmonic error on the finer synthetic channel and no worsening on refinement. Depth averages at single points are diagnostics only.

## Calendar and protection

Offline, research-only evaluation of Sturgeon's San Francisco Bay geometry and current correction. Keep the existing Bay forecast, production region files and previous research unchanged. Reuse the NOAA NCEI January 2021 public catalogue recovered in the Bay shelf experiment. Allow bounded, verified public DAP requests for one 5 January 2021 09 UTC static grid from the n000 spatial file and its metadata. Total response allowance 12,000,000 bytes, including failed or partial requests at their reserved sizes. No hydrodynamic variables or observation targets, salinity, temperature, moving water levels, annual windows, protected data or 2025 resources may be queried in the mesh acquisition. Run all hydraulic calculations only on the designated compute guest. No deployment.

Use only the archived Bay prism clocks and earlier NOAA comparison data separately identified in these plans. No new predictions or targets from NCEI. The 2021, 2023 and 2024 issue windows have already been inspected in previous experiments. The earlier fits use 2020 or 2022. Keep historical issue support and measurement quality flags. Use no 2025 or other protected measurements. These are research hindcasts at historical launch times. Later revisions may be present. No forecast superiority follows from beating the unissued harmonic product.

## Limits

Flux continuity in the weak finite-element equations is different from integrating an averaged nodal velocity back across each land edge. Neither property by itself validates tidal amplitude in the real Bay. A stationary correction supplies no observational forecast.
