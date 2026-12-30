# Can the offline pool builder preserve a surveyed footprint without moving the installed map?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/terrain-outline-builder-20261230.html) · Whole-system quality assessment · 2026-12-30 · completed

The offline terrain builder now uses shared surveyed corners for matching terrain blocks. The installed pool archive and live shape remain unchanged.

## Question

Can terrain preparation generate the exact verified cell outline and report its physical plan area without changing legacy sampling or any stored map?

## Method

Confine the change to offline builds of matching surveyed cells. Use the native source-grid rule to identify terrain. Keep the generic cell helper and existing survey bin preparation reproducible. Use the same candidate for signed terrain across latitudes. Stale or missing grid information must fall back to the current format. No new operational point files or edits to regions.

Verify all eligible samples and areas against the archived candidate, compare legacy and surveyed bin outputs, test unsupported and missing metadata, holes and shared cells, and exercise a multi-latitude synthetic grid. Compare every regional map byte before and after. Run preparation tests and relevant publication and grid regression tests, retain negative controls and note any remaining uncertainty.

Adopt only the offline preparation code on exact agreement and no installed map changes. Requiring a later map review before using a regenerated point set follows the failed water-support comparison.

## Measured

Candidate coordinates, cell footprint, area, protected geometry identities, regression totals and runtime dependencies.

## Results

An in-memory rebuild of McCormack-Williamson reproduced the approved grid candidate with all 1,500 points. Its 546 source cells have 5,449,085 square metres of plan area when rounded. The builder now reports that known area for matched terrain.

Little Franks Tract kept the sounded-bin calculation, with 318 positions and the same estimated area. Four synthetic latitude tests retained a hole and the expected 110,000 square metres. Missing and stale sources retained their old interpretation.

All 14 tracked regional JSON source digests agreed before and after both in-memory builds. Two proof runs matched byte for byte. All 60 targeted pool, shoreline, ground and publication tests passed.

## Physics

When a source raster is identified, shared integer corners preserve its wet-cell union. Sampling density does not determine the surveyed cell area. Legacy point sources do not define that same rectangular grid.

## Prediction

Only optional preparation changed. The current viewer and hydraulic model keep the existing coordinates. The previous study found weaker static map support for regenerated samples, which still requires separate validation.

## Decision

Retain the offline preparation correction locally and leave existing published map inputs in place. No solver, stage, volume or active seed change.

## Limitations

Correct preparation does not establish better hydrology or display support. Archive comparisons stay on their original coordinates.

## Reproduction

Add the prior terrain_coordinate_audit_20261230 folder to PYTHONPATH, run verify.py twice and compare proof.json. Run the Python tests for bay_banks, display_water, flooded_ground, ground_projection, network_pools, pool_topology, pool_water and pool_terrain.

## Record history

- 2026-12-30 · Recorded controls, acceptance criteria and exclusions before inspecting the new test results.
- 2026-12-30 · Integrated only optional preparation, verified survey and legacy cases and kept the active archive byte-identical.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/terrain-outline-builder-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/terrain-outline-builder-20261230.json)
