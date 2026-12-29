# Which missing water actually connects to the Bay inside the gate?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/rims-connected-20261229.html) · Bay and coastal interfaces · 2026-12-29 · completed

The apparent 160.52 km² mapped-water omission fell to 31.19 km² when restricted to water connected to the Bay in the clipped region.

## Question

A projected east-of-entrance clip found 160.5 km² of mapped water outside the edge-preserving mesh. How much of this is actually connected to the Bay instead of the outer coast or an isolated pond?

## Method

Recompute the independent clipped shoreline overlay and preserve the earlier totals. Retain the same projected 544,200 m east line through the entrance. In each separate model and mapped polygon identify the area connected through water to the same seed near Angel Island used in the survey checks. Require the seed to lie in exactly one positive-area polygon in each layer. Keep all non-core pieces as their own category. Do not discard any disagreement.

Partition model and map into core, other water and outside, and tabulate their pairwise intersections for the full, original, cavity and sleeve grids. Record coordinates and areas of the largest omissions and additions. Report each model component's agreement with map water, and distinguish land-versus-water disagreement from disagreement over connectivity. No experiment may extend the hydraulic source into excluded parts of the map.

## Measured

Require the original map-only, model-only and shared support to be reconstructed to 0.1 m². Require the two simplified shore-preserving cases to reproduce the full connected geographic support at the same tolerance. Explicitly report isolated and outer-coast pieces. A polygon connection alone cannot establish exchange, bed depth or tidal flow.

## Results

The full hydraulic mesh and map had 1,121.16 km² of connected water in common. Another 21.22 km² of the connected hydraulic mesh fell beyond the independent water polygon.

A separate 129.33 km² of mapped water missing from the model was disconnected in the clipped map. This included an 85.24 km² coastal patch. Both new geometries exactly retained the source in this test.

## Physics

A geographical cut through the entrance still includes isolated water and parts of the Pacific on the landward side. Separate river and marsh elements may also represent water omitted by this Bay mesh.

## Prediction

Coverage is a geography check only. It cannot establish exchange or skill.

## Decision

Inspect the largest two remaining mapped omissions and largest model-only patch against independent aerial imagery.

## Limitations

The clipping line can bisect the shore outside the mouth. The map may include controlled ponds, inland lakes and seasonal floodways, and a missing crossing in either data source can disconnect an entire section of real water.

A physical model test cannot authorize an operational change. No deployment.

## Reproduction

Run quickcheck.py for the compact numerical audit, then use the linked replay guide for the complete computation. The input index distinguishes historical publications, station files and code identities.

## Record history

- 2026-12-29 · Registered hypotheses, calendar and acceptance rules before the calculation.
- 2026-12-29 · Inspect the largest two remaining mapped omissions and largest model-only patch against independent aerial imagery.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/rims-connected-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/rims-connected-20261229.json)
