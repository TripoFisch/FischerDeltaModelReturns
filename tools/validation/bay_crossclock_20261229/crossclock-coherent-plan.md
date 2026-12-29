# Can every point in a reversing opening turn at the same instant as its section?

Can we correct the remaining local timing error without breaking continuity or adding an artificial source?

## Design

Freeze the previous joint spatial profiles. At each moving opening set the desired normal speed to the interpolation of endpoint mean transport divided by the moving mean depth. Pointwise transport interpolation conserves the section but allows different local reversal times. Its normal transport error is linear along the opening and has zero integral. Correct the difference by a polynomial lift over the incident triangles, keeping both endpoint velocity fields intact.

Test a divergence-free cubic streamfunction on a triangle split into three parts at the centroid. Set each vertex streamfunction to zero. Solve for endpoint gradient vectors supplying the prescribed normal transport, with no additional normal transport at shore edges where conditions permit. Use zero endpoint gradients away from openings. Match value and gradient traces along each shared edge. Specify a unique physical normal derivative at the midpoint from the endpoint gradients. The rotated gradient supplies a continuous correction with vanishing total flux on untouched edges.

As alternatives place a quadratic streamfunction in the aperture triangle alone, allowing tangential jumps, and place a continuous linear correction in the incident patch with a quadratic shared-edge bubble for each unintended integrated flow. Compare exact correction slopes, shared-face jumps, divergence and tangential effects, including the physical openings. Record geometry conditioning. Check independent interior points and edge samples. Reuse no field measurements.

## Evidence and decision

Require the earlier pressure budgets, integrated extra transport below 10⁻⁸ m³/s at every edge, correction jumps below 10⁻⁸ m/s at wet interfaces and divergence below 10⁻⁸ m/s in the supplemental transport. Compare the face reversal at each mapped axis to the interpolated endpoint target and retain every sign disagreement. Separate numerical snapshot error from between-snapshot error.

## Calendar and protection

The inputs are the six mapped trial openings and 25 original contacts from the prior interface test. Preserve all geometry, discharge series, forcing and endpoint solutions. Use the original mild day then the stronger original, sleeve and full survey grids separately. Retain each native frame interval and report spacing explicitly. All examples are previously studied input scenarios. No new measurements, external requests, 2025, C97, product changes or release. Use one CPU and 3 GiB on the local Proxmox guest.

## Limits

Exactly matching simultaneous reversal is a numerical condition chosen for a one-section handoff. It is not an observed law for banks in real channels.
