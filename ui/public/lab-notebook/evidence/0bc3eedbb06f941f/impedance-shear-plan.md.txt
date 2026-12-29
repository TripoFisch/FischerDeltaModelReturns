# Can a higher-order edge shape keep both flow accounting rules without the steep velocity gradients?

Can we use the free shape along an edge to reduce artificial shear while preserving the opening and neighboring flows?

## Design

The continuous quartic candidate passed discharge and jump checks, yet its largest gradient ratio was 3.57 against a limit of two. Leave all nodal changes and target edges fixed. On each neighboring edge use a sixth-degree basis that vanishes at its endpoints and midpoint and integrates to zero even when multiplied by linear depth. For edge coordinate s, the basis is s(1−s) times the difference between (2s−1)⁴ and three sevenths of (2s−1)². Extend using the same two barycentric coordinates on both sides.

Consider two separate choices for the free coefficient. First set the added bubble derivative to zero at both endpoints, so the change there is only the ordinary nodal linear interpolation. Second minimize the integrated squared along-edge derivative using six-point Gauss quadrature, independently on each edge. These formulas depend on local geometry and imposed currents alone. Keep a zero-change control to reproduce the original quartic result.

Repeat the first 97 time steps on the original grid. Check all previous endpoint, moment, trace, gradient and volume criteria and record failures. The four-point Gauss rule integrates the seventh-degree velocity times depth exactly. Extend any passing candidate to the two other layouts and the later original-grid subset without tuning.

## Evidence and decision

Keep the original ratio of two, all speed, normal and tangential continuity, direction and budget tests. No selection on a failed gate. Retain both comparisons even when neither passes.

## Calendar and protection

This independent Sturgeon 2.1.3 experiment uses one CPU and up to 3 GiB on the designated compute guest. Offline only, using the three frozen 2021 survey-based meshes, existing tide equations and previously examined December 2026 model forcing from the passage study. No 2025, C97, protected field dates, new observations, agencies, calibrations, release files or deployments. The input discharges are known. Reserve each separate forcing and geometry for transfer until its declared comparison is fixed.

## Limits

The original forcing is already known. A derivative at a vertex is not a direct measure of turbulence. The screen is intended to prevent an artificial steepening from entering a particle calculation.
