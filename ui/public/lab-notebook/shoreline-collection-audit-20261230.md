# Can the same shoreline be valid on screen and fail in a geographic calculation?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/shoreline-collection-audit-20261230.html) · Whole-system quality assessment · 2026-12-30 · completed

The map and the pool particle guard disagree about internal lines through mapped water. All 201 deliberately selected short paths in six regions were inside water and still blocked. These paths cannot measure how often particles get stuck.

## Question

Do the nine regional water maps contain overlapping pieces that break geometric checks or create ambiguous water boundaries?

## Method

Evaluate all nine regional display_water.json assets in the current local checkout with the native validator and independent GEOS validity for individual parts and assembled features. Keep coordinates, reach membership, source information, connectivity notes and overlay properties unchanged. Report individual defects and every invalid feature. Count overlapping interiors and shared edge segments separately from point contacts. Test whether the browser uses union or parity across different polygons. No external data or issued caches.

Use a spatial index for candidate pairs. Compare an explicit union of valid parts to the summed area in a common equal-area projection for each region. Count same-feature conflicts and overlaps with separate features. Check the evidence for the Bay, then apply the same screens to the other regions. Do not silently repair a self-intersecting component, collapse a hole or infer hydraulic connectivity from coincident map features.

If defects are confined to feature grouping, investigate a lossless partition in a separate follow-up. If a water mask or geometry use is affected, reproduce it on synthetic and real examples before an implementation change. Preserve the original files and document any failed checks.

## Measured

Feature and part counts and validity, positive overlap, shared edge contacts, duplicate area, browser conventions and geometric operation failures.

## Results

All nine map files passed the reader. Of 31,692 components, 30 were individually invalid across five regions. Those components remain listed and were excluded from unions and pair counts. All 7,880 Bay polygons were individually valid, but one assembled feature was invalid. Within that feature we found 12,342 pairs sharing edges and 273 pairs with overlapping interiors.

The summed Bay component area exceeded its union by 40.10 square kilometres. This measures multiple counting where polygons overlap. No missing water area can be inferred from it.

The browser accepted all 11 points on each of the 201 short paths inside the exact local union. The Rust pool guard blocked every path. This included 40 paths in the Bay, the nearest passing about 9 m from a stored pool point. A synthetic interior path away from a seam stayed clear and a synthetic shore blocked passage.

Both runs returned byte-identical reports, coordinates and decisions. We did not observe a live particle taking these steps.

## Physics

A tile boundary inside continuous mapped water gives no evidence of a physical bank. Preserve true land edges, islands, coverage limits and hydraulic connectivity.

## Prediction

The affected check applies to movement of ambient pool symbols. No change to flow, salt, tracer transport or prediction accuracy has been demonstrated.

## Decision

Test a conservative bank filter against the full mapped boundary, dry crossings and pool locations. Keep current assets and solver unchanged while comparing alternatives.

## Limitations

Display regions intentionally include multiple independent overlays. The union of polygons does not establish wetting depth, navigability or a model connection.

## Reproduction

Run water_contacts.py with an empty output folder and compare the nine reports and stdout with the checked-in copies. Run probes.py to produce probes.json there. Compile packet.rs with rustc --edition=2021 -O and run node --experimental-strip-types browser.mjs with the output folder and executable path from the project root. The original baseline commit is recorded in the design.

## Record history

- 2026-12-30 · Recorded controls, acceptance criteria and exclusions before inspecting the new test results.
- 2026-12-30 · Reproduced the disagreement in the original TypeScript and Rust code and held all model changes.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/shoreline-collection-audit-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/shoreline-collection-audit-20261230.json)
