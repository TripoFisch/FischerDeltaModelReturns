# Can the six mapped interfaces share a continuous transport field?

Does interpolation of local water transport preserve travel direction and the integrated opening budget?

## Design

Use the earlier joint tangent and interior correction to reconstruct a continuous degree-six velocity at each end of every interval. Verify an independent interpolation lattice and compare the earlier certification at exact time slices. For each opening use a four-point Gaussian line integral with varying depth. Compare velocity interpolation with interpolating depth times local velocity, then dividing by local water depth at the desired time. Distinguish the pointwise section integral from the older numerical mean-depth convention.

As two alternatives compare the mean-section time weight extended through the neighbouring cell and an interface-only adjustment of normal transport. Test across all shared edges incident to the six apertures including the spatial endpoints. Evaluate the native mapped axis, not the centre of a wide section. At quarter, half and three-quarter times report first-sign reversals near slack and adverse point directions. Compare exact linear discharge slack with each interpolated trajectory’s pointwise slack where the face changes sign.

## Evidence and decision

Require continuity to 10⁻⁸ m/s, the specified section budget, and zero wrong signs above 10⁻⁶ m³/s at all tested times. If an exact slack case is ambiguous keep it separate. Report direction and time failures even for a conserved section.

## Calendar and protection

The inputs are the six mapped trial openings and 25 original contacts from the prior interface test. Preserve all geometry, discharge series, forcing and endpoint solutions. Use the original mild day then the stronger original, sleeve and full survey grids separately. Retain each native frame interval and report spacing explicitly. All examples are previously studied input scenarios. No new measurements, external requests, 2025, C97, product changes or release. Use one CPU and 3 GiB on the local Proxmox guest.

## Limits

The six interfaces use a trial spatial current. A physical bank measurement may reverse sooner than a whole-section integral. This test examines consistency with the chosen opening definition.
