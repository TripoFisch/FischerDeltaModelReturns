# Does the discharge balance hold between moving tide snapshots?

When depth and speed vary simultaneously, can a time blend preserve the channel budget throughout an interval?

## Design

Retain every archived velocity, depth, contact and signed discharge snapshot. Compare each true interval at quarter, half and three-quarter time against a target linear in discharge. Compare endpoint velocity held fixed, linear velocity and linear discharge using the edge-mean water depth for each face. For a second independent alternative interpolate momenta at each vertex and divide by current vertex depth before forming the edge mean. Verify midpoint error against the exact speed and depth cross term. Integrate the error over each whole interval analytically for linear velocity and linearly changing depth.

At all 31 channel connections use the existing numerical discharge convention of edge-mean speed times edge-mean depth, summed across each contact. Keep the six experimental changes separate from the earlier 25 and report failed budgets, sign and annualised assumptions separately. If a crossing dries, flag its targets and avoid dividing by vanishing water. Do not assume continuity of a face-rate reconstruction inside the surrounding mesh.

## Evidence and decision

Report the earlier 0.0001 + 0.00001 times absolute target strict budget and 0.01 + 0.000002 times absolute target release budget, both in m³/s. Require target signs outside 10⁻⁶ m³/s and every release budget to pass. Retain flux maxima, integrated absolute and signed volume residuals and spacing. Transport weighting needs to recover the endpoint budgets to roundoff.

## Calendar and protection

The inputs are the six mapped trial openings and 25 original contacts from the prior interface test. Preserve all geometry, discharge series, forcing and endpoint solutions. Use the original mild day then the stronger original, sleeve and full survey grids separately. Retain each native frame interval and report spacing explicitly. All examples are previously studied input scenarios. No new measurements, external requests, 2025, C97, product changes or release. Use one CPU and 3 GiB on the local Proxmox guest.

## Limits

A linear target in discharge is a test of discrete consistency between snapshots. It does not establish the true discharge, pulse timing or performance of a particular live forecast interpolator.
