# Can a closed map outline preserve islands and separate channels?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-pool-topology-20261230.html) · Whole-system quality assessment · 2026-12-30 · completed

At Franks Tract and Discovery Bay, the viewer closed pieces of shoreline across open water. Reassembling the original edges restored missing water and kept the islands dry on the map.

## Question

Does the outline used on the map represent the same mixed pools as the hydraulic sampling points, and can the geometry be published safely?

## Method

Investigate the simplified pool shoreline paths flagged by the temperature inventory. Inspect the public map and both editor paths, the source generator and all hydraulic and transport consumers. Preserve all prior snapshots, the existing points, pool IDs and network geometry. Run a failing control on an open edge, an interior island and disjoint pieces before changing any shared code. Evaluate current and corrected behavior on all available pools. Include other regions if they use this contract.

Compare polygon coverage, area, self-intersections, containment of the original sampling points, separated shores and holes against the unsimplified authorized source when available. Treat shoreline uncertainty explicitly. Require structurally valid closed rings, no fabricated edge joins, no new water on previously supported islands and no solver or particle-input edits. If a full ring cannot be recovered do not draw a guessed polygon. Preserve prior notebook evidence with snapshots where needed. Test rendering with automated UI and build checks and document the explicit limits.

Validate previously rendered versions, and check that older incompatible shapes fail safely. Do not switch a hydraulic shape or reallocate stored water based on the display.

## Measured

Rings and holes, supported points and areas, geometry checks, renderer and regression results.

## Results

The baseline accepted an incomplete shoreline and had no way to group a lake, its island and a separate basin. Both controls failed before the repair. Three of six old multi-polygons were invalid.

The six sets of original edges reproduced all 6,963 particle positions, the six sampled areas and every simplified path. All six reconstructed geometries are valid. Franks Tract has 26 islands. Discovery Bay has four separate water surfaces and five holes.

A union of repaired old fills missed 398 particle positions, including 121 at Franks Tract and 265 at Discovery Bay. The new boundaries miss two positions, by 0.328 m and 0.088 m. Both are within coordinate rounding. No point was moved.

All 116 selected Python tests and 85 UI tests passed along with the type check and production build. Offline Chromium returned the same geometry from the viewer and both editor paths. The artificial island and the gap between basins remained dry on canvas. The harness supplies the site palette, after the first run failed to load it.

## Physics

The same edge crossings that locate particles identify which enclosed areas are water. A two-point edge can complete a shoreline. Closing each partial path separately can bridge an inlet or drown an island.

## Prediction

Fixed map support alone gives no new evidence about exchange, mixing or forecast accuracy. The old malformed fills have no unique area. The comparison uses a repaired proxy and does not measure pixels on a live WebGL basemap.

## Decision

Retain the grouped polygons for display. Preserve the original regional file, particle samples, channel connections and storage values. Bind each supplement to the exact pool input. Skip ambiguous older paths and leave the editor marker available.

## Limitations

This tests the geometry displayed in the browser. A boundary on a map does not validate a hydraulic control or indicate a changing water level.

## Reproduction

Follow the offline and public-input checks in the accompanying guide. The supplementary coordinates and the regression tests work without contacting a map service.

## Record history

- 2026-12-30 · Recorded controls, acceptance criteria and exclusions before inspecting the new test results.
- 2026-12-30 · Retrieved the configured sources and confirmed failures before touching the publisher. Repeated the reconstruction and preserved previous evidence before retaining the display repair.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-pool-topology-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-pool-topology-20261230.json)
