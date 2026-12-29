# Do narrow channels retain the right water after coarsening?

Keeping an exact shoreline need not preserve a deep channel through a broad triangle. Can conservative overlap integration recover the original wet prism without adding stations or tuning depths?

## Design

Use the complete connected fine support and both preregistered cavity geometries, retaining mixed and dry triangles exactly. Prepare the method before inspecting any gauge scores. Keep the original nominal nodal-depth result separate from the integrated-element alternative. If the proposed cavity geometry fails any support, perimeter or mixed-element guard, leave it out of the pressure trial and record the exclusion.

For every fully wet receiving triangle intersect the original fully wet fine triangles it overlaps. On each polygon integrate the original linear depth by evaluating it at the area centroid. Verify the summed area of intersecting patches for both fine and coarse triangles independently. Reuse the existing native wet-element rule unchanged on partial and dry triangles. Check that the two meshes retain the same partially inundated elements and wet area. Keep original nodal depths and handoff areas, changing only the integrated element volume and the corresponding depth in the pressure equation.

Check an analytic tilted plane on a pair of crossed diagonals, a uniform layer, global storage and input pressure amplitude. Resolve the main lunar tide and a steady unit freshwater pulse with both methods, comparing to the full connected mesh using the same ten stations and Earth rotation. Preserve disagreement in individual triangles and responses. Every solve must independently pass continuity, momentum, rotation and power checks.

## Evidence and decision

Keep a candidate for a broader comparison only with less than 10⁻⁸ relative change in active volume and active area, each intersection-area closure within 0.01 m² per cell, positive volumes and all inherited support checks. Require the same valid wet topology as the active reference and all normalized solver residuals below 10⁻⁷. Report forcing-response errors relative to the connected fine grid, with magnitude and direction at the four meter locations and the five interior stage sites. A closer manufactured response alone cannot select a deployment.

## Calendar and protection

Local research on Sturgeon 2.1.3. Use only the previously verified static January 2021 NOAA SFBOFS geometry and the original map, pressure and gauge checks in bay_fvcom_20261229, bay_shoal_20261229 and their linked Bay studies. Original controls, raw files and scripts remain immutable. No new data requests. No 2025, C97 or other protected observations or campaign dates. Run all numerical work with one processor on the designated research guest. Keep data outside Git and retain compact reproducible scientific evidence. No public score, released code or deployment change.

## Limits

Geometric integration cannot resolve subelement current paths or recover missing bathymetry. The partial wet-element rule retains a finite starting waterline. Real tidal drying and flooding are outside this fixed-support test.
