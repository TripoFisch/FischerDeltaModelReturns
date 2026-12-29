# Is the post-restoration tidal storage at Dutch Slough missing from the simulation?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-dutch-extent-20261229.html) · Bay-Delta water pathways · 2026-12-29 · completed

Part of the restored footprint falls outside all represented water, especially the west and east parcels.

## Question

Reconnected tidal marsh can exchange water even when the main route looks narrow. How much tidal storage can the mapping support without counting the same water twice?

## Method

Use orthophotos or Sentinel-2, terrain flood fill from the documented breach locations and separation from the existing mapped route. Compare multiple water-level thresholds, masks along legal waterways and the mapped basin or channel area already represented. Distinguish surface and storage support and unknown culverts. Report prior opening evidence and dates. Where bed clearance or source datum is ambiguous, keep this diagnostic.

## Measured

Use no station measurements or salt scores to place a breach. No hydraulic edits in this experiment. A water pixel or low point behind a levee is insufficient evidence. Reject an inferred connection without topological and independent evidence.

## Results

After buffers and overlap checks, the west candidate is 773,300 m² of about 1,004,187 m². The eastern candidate is 584,500 m² of about 584,827 m².

Only 25,400 m² of the roughly 277,952 m² borrow area remains in this screen. Neither original optical classification connects the remaining land as continuously open water.

## Physics

An impounded pool and a tidal floodplain are different kinds of storage. The large excluded fraction of the borrow area makes double counting particularly likely.

## Prediction

No water is added by this calculation.

## Decision

Keep only distinct footprints for a dated elevation and connectivity test.

## Limitations

The polygons are traced on aerial imagery. Their boundaries do not establish surveyed easements, gate operation or bed elevations.

Use the existing six own-water development cases from August 19, September 3, October 3, October 18, November 2 at 08 UTC and November 19 at 12 UTC in 2026. Keep each original issue cutoff. The first five trace 336 hours and the last traces 332. For reconstruction, historical external forcing can contain information learned later. Do not touch protected cases. The physical control is the guarded initialization at 77abf861, with the same seven-day warm-up and the same 8 of 43 sites excluded from initialization. No competitor output may enter the solution. Cases are reused and their lead periods overlap. The observed times need not be the original delivery times. Site offset, depth, event-related gaps and instrument drift remain possible.

## Reproduction

Use the study guide and pinned inputs. Preserve the case clocks, station exclusions and earlier controls. Recreate intermediate arrays in separate private scratch.

## Record history

- 2026-12-29 · Registered the method and acceptance tests before looking at its results.
- 2026-12-29 · Recorded the results and the decision. No deployed settings changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-dutch-extent-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-dutch-extent-20261229.json)
