# Could mapped channels explain the apparent isolated floodwater?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-flood-boundary-20261230.html) · Bay-Delta water pathways · 2026-12-30 · completed

USGS polygons cover most of the independently detected water that appeared isolated in the Woodland window. Allowing mapped origins improved placement but a shifted map did just as well.

## Question

Where do national waterway and wetland records place channels, ponds and marshes in the Yolo Bypass? Can they recover the isolated water in another camera?

## Method

Identify public hydrography lines, surface polygons, wetlands and summer aerial photography over Woodland. Project onto the earlier grid and compare location only.

## Measured

Record source, dates, support, alignment and classification diagnostics. Test mapped entrances against the earlier connected front at equal predicted area.

## Results

The hydrography query returned 31 flowlines, four area polygons and no separate water bodies. The wetland service supplied 28 features. The queried summer aerial catalog had no scenes.

Of 1,668 apparently isolated predictions that Landsat 7 also classified as wet, 1,246 touched a USGS area polygon. Within 60 m the overlap reached 1,361. Lines limited to streams and ditches touched only 18. Artificial paths can stand for a polygon interior.

An upstream-only front missed 13.18% of locations. Allowing origins at mapped channel, water and pond pixels reduced that to 7.69%, against 7.80% for unrestricted historical placement and 7.74% for repeated independent pools. At 80% visibility the combined map missed 9.00% versus 9.13% without the inlet constraint.

Moving that combined origin mask 300 metres east lowered the primary error slightly further to 7.65%. One pass worsened by two pixels versus free historical placement.

## Physics

Much apparent isolation has cartographic support. Comparable accuracy from translated origins prevents identification of the physical connectivity.

## Prediction

Historical floodway diagnostic only. No operational or forecast score changed.

## Decision

Retain the map overlay as an independent location diagnostic. Do not change a flow path, add a gate or promote a new source map.

## Limitations

A canal polygon does not identify an opening or flow direction. Modern features can differ from historical flood boundaries. USGS edits can follow the observed dates by many years.

Five of six clear measured satellite passes are in one winter. Imagery, a truncated field of view and wetland inventory can share errors.

## Reproduction

Follow README.md in tools/validation/delta_flood_boundary_20261230. Fetch the station and image windows, then run verify.py offline. The complete acquisition cache remains outside the repository. The numerical replay matched all eight result files.

## Record history

- 2026-12-30 · Registered before checking vector or aerial coverage for the Yolo window. Prior satellite, ground and connected-front performance are known.
- 2026-12-30 · Completed the registered study and repeated the shared diagnostics offline. All 1,080 position, 216 flow and 36 bank checks passed. No operating assumptions changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-flood-boundary-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-flood-boundary-20261230.json)
