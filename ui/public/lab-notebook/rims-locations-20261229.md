# Could a perfectly wet triangle still be reported missing?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/rims-locations-20261229.html) · Bay and coastal interfaces · 2026-12-29 · completed

Two apparent water gaps were search failures. In both cases the correct triangle ranked thirteenth when the existing search checked twelve.

## Question

The earlier Bay mesh contained two disagreements about which survey centroids were outside the water. Is a search among the nearest twelve triangle centres missing real containment?

## Method

Rebuild the exact existing mesh from its frozen source and retain the original mask, including the four triangles already known to lack any finite-edge connection. Compare all retained source centroids with the package's twelve-nearest-centroid test and independent triangular point location. Audit the whole test before examining the two known cases individually.

Use a geometric fallback on the package misses only. Query candidate bounding boxes and accept a point only if a triangle polygon covers it. Preserve all original successes, using the smallest containing element index on a tie. Independently test a 64-centre search on the original unresolved cases. Report centre rank, coordinates, aspect ratios, nearest triangle, volume, area and incidence of disagreement for each affected survey centre. Never add a wet triangle as a remedy for a locator disagreement.

## Measured

Require exact agreement on occupied and absent survey centres with independent triangular location, no loss of originally accepted points and retention of the four disconnected misses. Check special cases on a stretched synthetic triangle surrounded by closer non-covering centroids, a boundary, island-like empty space and an exterior point. Score the new search separately from any change in the mesh.

## Results

At 101,404 source centres the initial search missed 164. A bounding-box search and exact inclusion test recovered cells 42,097 and 84,542. The resulting hit mask agreed with the independent triangle locator.

All earlier hits stayed unchanged. The 162 remaining misses include four disconnected triangles outside the retained pressure domain. A deliberately elongated synthetic triangle confirmed why a bounded centre search can miss an interior point.

## Physics

Spatial search errors and unresolved wet coverage have separate causes. A failed containment search need not imply missing water.

## Prediction

There is no measured forecast comparison in this geometry test.

## Decision

Keep the exact fallback for research. Do not move observations or fill the disconnected areas.

## Limitations

A centroid check tests one point per triangle. Even perfect point location does not restore omitted area, exclude all unintended land or certify a valid cross-section.

A physical model test cannot authorize an operational change. No deployment.

## Reproduction

Run quickcheck.py for the compact numerical audit, then use the linked replay guide for the complete computation. The input index distinguishes historical publications, station files and code identities.

## Record history

- 2026-12-29 · Registered hypotheses, calendar and acceptance rules before the calculation.
- 2026-12-29 · Keep the exact fallback for research. Do not move observations or fill the disconnected areas.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/rims-locations-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/rims-locations-20261229.json)
