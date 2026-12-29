# Which missing water actually connects to the Bay inside the gate?

A projected east-of-entrance clip found 160.5 km² of mapped water outside the edge-preserving mesh. How much of this is actually connected to the Bay instead of the outer coast or an isolated pond?

## Design

Recompute the independent clipped shoreline overlay and preserve the earlier totals. Retain the same projected 544,200 m east line through the entrance. In each separate model and mapped polygon identify the area connected through water to the same seed near Angel Island used in the survey checks. Require the seed to lie in exactly one positive-area polygon in each layer. Keep all non-core pieces as their own category. Do not discard any disagreement.

Partition model and map into core, other water and outside, and tabulate their pairwise intersections for the full, original, cavity and sleeve grids. Record coordinates and areas of the largest omissions and additions. Report each model component's agreement with map water, and distinguish land-versus-water disagreement from disagreement over connectivity. No experiment may extend the hydraulic source into excluded parts of the map.

## Evidence and decision

Require the original map-only, model-only and shared support to be reconstructed to 0.1 m². Require the two simplified shore-preserving cases to reproduce the full connected geographic support at the same tolerance. Explicitly report isolated and outer-coast pieces. A polygon connection alone cannot establish exchange, bed depth or tidal flow.

## Calendar and protection

Local research on Sturgeon 2.1.3. Use only the previously verified static January 2021 NOAA SFBOFS geometry and the original map, pressure and gauge checks in bay_fvcom_20261229, bay_shoal_20261229 and their linked Bay studies. Original controls, raw files and scripts remain immutable. No new data requests. No 2025, C97 or other protected observations or campaign dates. Run all numerical work with one processor on the designated research guest. Keep data outside Git and retain compact reproducible scientific evidence. No public score, released code or deployment change.

## Limits

The clipping line can bisect the shore outside the mouth. The map may include controlled ponds, inland lakes and seasonal floodways, and a missing crossing in either data source can disconnect an entire section of real water.
