# Do narrow channels retain the right water after coarsening?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/rims-volume-20261229.html) · Bay and coastal interfaces · 2026-12-29 · completed

Integrating the original linear depths over each new triangle recovered the wet volume and reduced discrepancies in both test flows.

## Question

Keeping an exact shoreline need not preserve a deep channel through a broad triangle. Can conservative overlap integration recover the original wet prism without adding stations or tuning depths?

## Method

Use the complete connected fine support and both preregistered cavity geometries, retaining mixed and dry triangles exactly. Prepare the method before inspecting any gauge scores. Keep the original nominal nodal-depth result separate from the integrated-element alternative. If the proposed cavity geometry fails any support, perimeter or mixed-element guard, leave it out of the pressure trial and record the exclusion.

For every fully wet receiving triangle intersect the original fully wet fine triangles it overlaps. On each polygon integrate the original linear depth by evaluating it at the area centroid. Verify the summed area of intersecting patches for both fine and coarse triangles independently. Reuse the existing native wet-element rule unchanged on partial and dry triangles. Check that the two meshes retain the same partially inundated elements and wet area. Keep original nodal depths and handoff areas, changing only the integrated element volume and the corresponding depth in the pressure equation.

Check an analytic tilted plane on a pair of crossed diagonals, a uniform layer, global storage and input pressure amplitude. Resolve the main lunar tide and a steady unit freshwater pulse with both methods, comparing to the full connected mesh using the same ten stations and Earth rotation. Preserve disagreement in individual triangles and responses. Every solve must independently pass continuity, momentum, rotation and power checks.

## Measured

Keep a candidate for a broader comparison only with less than 10⁻⁸ relative change in active volume and active area, each intersection-area closure within 0.01 m² per cell, positive volumes and all inherited support checks. Require the same valid wet topology as the active reference and all normalized solver residuals below 10⁻⁷. Report forcing-response errors relative to the connected fine grid, with magnitude and direction at the four meter locations and the five interior stage sites. A closer manufactured response alone cannot select a deployment.

## Results

The nominal volume errors of 0.350% and 0.274% fell to rounding precision without changing any shoreline edge. Every cell closed its area partition within 0.000001 m².

For a 1 m lunar tide at San Francisco, mean complex stage differences against the full mesh fell from 2.08 to 0.72 cm without the shore ring and from 1.06 to 0.48 cm with it. The latter still had a 7.80 cm/s mean complex velocity difference.

For the shore-ring mesh the steady unit river input left entirely at the sea to numerical precision. Both steady and oscillatory balances passed.

## Physics

The spatial integral preserves mass and part of the pressure transport. It cannot resolve within-element velocity structure.

## Prediction

These errors compare two calculations, without field measurements.

## Decision

Keep wet-volume integration for the physical comparisons. Judge actual water levels and currents separately.

## Limitations

Geometric integration cannot resolve subelement current paths or recover missing bathymetry. The partial wet-element rule retains a finite starting waterline. Real tidal drying and flooding are outside this fixed-support test.

A physical model test cannot authorize an operational change. No deployment.

## Reproduction

Run quickcheck.py for the compact numerical audit, then use the linked replay guide for the complete computation. The input index distinguishes historical publications, station files and code identities.

## Record history

- 2026-12-29 · Registered hypotheses, calendar and acceptance rules before the calculation.
- 2026-12-29 · Keep wet-volume integration for the physical comparisons. Judge actual water levels and currents separately.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/rims-volume-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/rims-volume-20261229.json)
