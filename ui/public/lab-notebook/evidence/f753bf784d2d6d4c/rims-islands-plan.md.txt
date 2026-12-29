# How much Bay water disagrees with the independent shoreline?

The simplified grid retained every original shoreline segment and cleared the forty original exclusion probes. Why do two new triangle centres still fall in explicit island outlines, and how much terrain does the map disagree on?

## Design

Use the existing Sturgeon water polygon, explicit island outlines, high-resolution model cut and three earlier simplifications. Compare full polygons in a common projected box using every grid vertex. Distinguish shared model and map areas, model-only water, and mapped water absent from the hydraulic domain. Report the largest discrepancies and centroids with coordinates. Compare exact containment for all original exclusion probes and keep support counts by named island. A new centre inside an outline is a warning even if the coarse and fine polygons happen to coincide.

Preserve the five-gauge and meter benchmark registration. Do not use overlay errors to select, repair or omit any benchmarked grid. Check validity in projected coordinates. If a grid folds under projection record it and separately take a geometric union of all triangles, reporting any overlapping area. Compare in a shared survey box and again landward of the Golden Gate. Keep the archive status, harbor boundary, tiny uncovered channels and separately modeled open ocean in mind.

## Evidence and decision

Require the two edge-preserving meshes to differ by less than 0.1 m² in projected footprint from the connected full reference. Require the independent area partition identity to close within 0.1 m². Report remaining map and island discrepancies even if the grids agree perfectly. Treat any new island-centre hit as preventing unqualified use of that coarsening. Distinguish changed coverage of a pre-existing cut-cell centre from a new centre falling within a retained source element.

## Calendar and protection

Local research on Sturgeon 2.1.3. Use only the previously verified static January 2021 NOAA SFBOFS geometry and the original map, pressure and gauge checks in bay_fvcom_20261229, bay_shoal_20261229 and their linked Bay studies. Original controls, raw files and scripts remain immutable. No new data requests. No 2025, C97 or other protected observations or campaign dates. Run all numerical work with one processor on the designated research guest. Keep data outside Git and retain compact reproducible scientific evidence. No public score, released code or deployment change.

## Limits

The package water polygon and explicit islands were digitized for different purposes. Each can disagree with a survey-derived grid or with real tidal flooding. No error metric here certifies a modern shoreline.
