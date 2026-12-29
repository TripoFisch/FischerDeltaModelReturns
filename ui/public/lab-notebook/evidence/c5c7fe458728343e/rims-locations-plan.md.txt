# Could a perfectly wet triangle still be reported missing?

The earlier Bay mesh contained two disagreements about which survey centroids were outside the water. Is a search among the nearest twelve triangle centres missing real containment?

## Design

Rebuild the exact existing mesh from its frozen source and retain the original mask, including the four triangles already known to lack any finite-edge connection. Compare all retained source centroids with the package's twelve-nearest-centroid test and independent triangular point location. Audit the whole test before examining the two known cases individually.

Use a geometric fallback on the package misses only. Query candidate bounding boxes and accept a point only if a triangle polygon covers it. Preserve all original successes, using the smallest containing element index on a tie. Independently test a 64-centre search on the original unresolved cases. Report centre rank, coordinates, aspect ratios, nearest triangle, volume, area and incidence of disagreement for each affected survey centre. Never add a wet triangle as a remedy for a locator disagreement.

## Evidence and decision

Require exact agreement on occupied and absent survey centres with independent triangular location, no loss of originally accepted points and retention of the four disconnected misses. Check special cases on a stretched synthetic triangle surrounded by closer non-covering centroids, a boundary, island-like empty space and an exterior point. Score the new search separately from any change in the mesh.

## Calendar and protection

Local research on Sturgeon 2.1.3. Use only the previously verified static January 2021 NOAA SFBOFS geometry and the original map, pressure and gauge checks in bay_fvcom_20261229, bay_shoal_20261229 and their linked Bay studies. Original controls, raw files and scripts remain immutable. No new data requests. No 2025, C97 or other protected observations or campaign dates. Run all numerical work with one processor on the designated research guest. Keep data outside Git and retain compact reproducible scientific evidence. No public score, released code or deployment change.

## Limits

A centroid check tests one point per triangle. Even perfect point location does not restore omitted area, exclude all unintended land or certify a valid cross-section.
