# How much Bay water disagrees with the independent shoreline?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/rims-islands-20261229.html) · Bay and coastal interfaces · 2026-12-29 · completed

Two new triangle centres inside island outlines distinguished the lighter simplification from the extra shore ring, even when the overall polygons coincided.

## Question

The simplified grid retained every original shoreline segment and cleared the forty original exclusion probes. Why do two new triangle centres still fall in explicit island outlines, and how much terrain does the map disagree on?

## Method

Use the existing Sturgeon water polygon, explicit island outlines, high-resolution model cut and three earlier simplifications. Compare full polygons in a common projected box using every grid vertex. Distinguish shared model and map areas, model-only water, and mapped water absent from the hydraulic domain. Report the largest discrepancies and centroids with coordinates. Compare exact containment for all original exclusion probes and keep support counts by named island. A new centre inside an outline is a warning even if the coarse and fine polygons happen to coincide.

Preserve the five-gauge and meter benchmark registration. Do not use overlay errors to select, repair or omit any benchmarked grid. Check validity in projected coordinates. If a grid folds under projection record it and separately take a geometric union of all triangles, reporting any overlapping area. Compare in a shared survey box and again landward of the Golden Gate. Keep the archive status, harbor boundary, tiny uncovered channels and separately modeled open ocean in mind.

## Measured

Require the two edge-preserving meshes to differ by less than 0.1 m² in projected footprint from the connected full reference. Require the independent area partition identity to close within 0.1 m². Report remaining map and island discrepancies even if the grids agree perfectly. Treat any new island-centre hit as preventing unqualified use of that coarsening. Distinguish changed coverage of a pre-existing cut-cell centre from a new centre falling within a retained source element.

## Results

The clipped projected footprints of both alternatives matched the connected source to less than 0.1 m². The interior-only alternative introduced one centre inside Montezuma Island and one inside Ogilvie Island. The shore ring introduced none.

The retained source and both alternatives covered 0.093 km² of the three explicit island outlines, compared with 0.148 km² for the previous geometry. The earlier simplification also covered four original cut-cell centres.

## Physics

Checking a finite set of discarded centres cannot establish an exact coastline. Even exact inheritance of the source retains geographic conflicts.

## Prediction

This is a fixed geographic diagnostic independent of measured stage and velocity.

## Decision

Withhold the lighter geometry from unqualified use. Keep the shore ring for further field and shoreline checks.

## Limitations

The package water polygon and explicit islands were digitized for different purposes. Each can disagree with a survey-derived grid or with real tidal flooding. No error metric here certifies a modern shoreline.

A physical model test cannot authorize an operational change. No deployment.

## Reproduction

Run quickcheck.py for the compact numerical audit, then use the linked replay guide for the complete computation. The input index distinguishes historical publications, station files and code identities.

## Record history

- 2026-12-29 · Registered hypotheses, calendar and acceptance rules before the calculation.
- 2026-12-29 · Withhold the lighter geometry from unqualified use. Keep the shore ring for further field and shoreline checks.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/rims-islands-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/rims-islands-20261229.json)
