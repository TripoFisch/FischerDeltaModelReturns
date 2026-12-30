# Where do Bay pool starting positions lack mapped water?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/bay-pool-support-atlas-20261230.html) · Whole-system quality assessment · 2026-12-30 · completed

Most unsupported Bay points are individual floodplain cells. The largest remaining differences among sampled water bodies are McCormack-Williamson and Liberty. Three other regions reveal a separate problem with discarding invalid polygons in geometric audits.

## Question

Which parts of the Bay account for 4,052 unsupported start positions, and how many are actual mapped pool samples rather than placeholders?

## Method

Read the original Bay Delta point geometry from the checksum-verified pool replay archive and the unchanged regional pool sources and supplements. Trace coordinates to their mapped inputs. Keep every start, including duplicates and singletons. Separate inactive or singleton representations from actual mapped points only where the geometry or code supports that distinction.

Compare exact display mask membership in production TypeScript with the union of valid polygon pieces in the previous bank filter study. Count coverage misses, inside coverage misses, overlay recoveries, mapped pool polygon support and distance to mapped water in local metres. Identify clusters and depths of disagreement without repairing, buffering or moving water. Check matched archived reach inputs in the other eight regions separately as controls.

Only propose a map change for a further test if an independent source supports the area. Flag uncertain coordinate provenance, outline or simplification issues and seasonal marshes for independent verification. Never fill a pool or change a seed from the two maps alone.

## Measured

Sample and pool counts by source, topology, location, distance and combined mask support, plus discrepancies between browser and reference union.

## Results

Reproduced the earlier marsh study counts from all 10,062 Bay positions. The 3,008 New Hope and 67 West of Snodgrass unsupported single-cell positions account for 3,075 of the 4,052 misses. A dry floodplain position alone is no reason to extend permanent water.

All six multipoint records matched their regional source samples exactly. The map covers 5,986 of 6,963 positions. McCormack-Williamson lacked 642 and Liberty 332, all inside their own source outlines. The median distances to the nearest mapped water were 76.94 and 46.85 metres respectively. All three other misses were within 0.66 metres. Four further records have no points and never entered these denominators.

All 33,964 positions in the other eight regions were supported in the viewer. The separate union of valid components disagreed with the viewer at 885 Mississippi positions, 5,314 Rhine positions and 4,174 Venice positions. It dropped flagged components by design. This discrepancy needs testing against complete geometry. The movement guard retains every flagged component edge.

Both mask and atlas outputs matched byte for byte across repeated runs. There were no duplicate points within any group or points beyond declared coverage.

## Physics

Single floodplain cells can wet and dry. A fixed map cannot distinguish that process from an error in bank location. The six pool outlines describe spatial support without independently measured depth or stage.

## Prediction

No change in model output or forecast score. The count audit reused previously inspected dates and point samples.

## Decision

Keep the masks unchanged. Test explicit polygon reconstruction against browser membership before using a valid-only union for full-region support. Keep seasonal cells separate from permanent water.

## Limitations

Published positions are not area or volume weights. These observations do not establish water depth, inundation dates, hydraulic response or the frequency of hidden symbols.

## Reproduction

Use the pool replay archive and per-region WKB outputs from the shoreline bank filter. In a new atlas subdirectory under the WKB output directory, run node --experimental-strip-types positions.mjs with the archive path and the new mask.json path. Run measure.py with that subdirectory and compare atlas.json. Distances use UTM zone 10 north.

## Record history

- 2026-12-30 · Recorded controls, acceptance criteria and exclusions before inspecting the new test results.
- 2026-12-30 · Separated seasonal cells and real pool outlines. Kept the three adverse regional comparisons visible.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/bay-pool-support-atlas-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/bay-pool-support-atlas-20261230.json)
