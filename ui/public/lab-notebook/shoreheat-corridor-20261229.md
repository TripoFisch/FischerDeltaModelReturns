# Is a straight snap to the nearest wet triangle plausible?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/shoreheat-corridor-20261229.html) · Water temperature from tidal creek to coastal inlet · 2026-12-29 · completed

The straight feeder-to-mesh line spends most of its length outside the mapped channel.

## Question

Does an aerially continuous water route from each Alviso meter to the connected Bay mesh follow the same direction as the nearest wet triangle?

## Method

For each of the two prior image windows, solve a four-neighbor shortest path through the three frozen water masks. Also test mapped shoreline alone and agreement between mapped shoreline and the central water mask. Begin at the nearest eligible pixel within 30 m of the station or report no support. End on the nearest reachable pixel in the full-grid wet footprint at zero level. Require positive depth above 0.1 m and connection to a marine open boundary.

Keep route length, direct projection distance, direction and bottleneck clearance. Use an alternative center-biased path minimizing length times one plus 25 m divided by distance to the nearest dry pixel. Keep the same four-neighbor adjacency and a separate eight-neighbor diagnostic for grid alignment. Do not connect across missing tiles or fill a dry gap. Evaluate the straight line to the prior nearest hydro point on each mask for the fraction beyond mapped water.

## Measured

Do not create a new connection from proximity alone. A continuous candidate requires support across masks and a plausible bank-following route without an intervening barrier. If there is no agreement or bed information, retain the discrepancy and identify the missing field evidence.

## Results

Only 19% of the 685 m direct line crosses mapped water. Spectral support varied from 20% to 26%. The main slough direct line had 94% mapped support.

All five four-neighbor masks connected the feeder neighborhood to the mesh over at least 981 m. The combined aerial and bank mask yielded 987 m, 993 m with a center preference and 797 m when diagonal moves were permitted.

Median clearance along the combined center-preferring path was nearly 11 m. A narrow part had just one 3 m pixel of clearance.

## Physics

Several masks identify a winding route, but a continuous surface appearance cannot establish an open bed or a working gate.

## Prediction

The route comparison has no observed discharge or point-transport score.

## Decision

Reject a direct snap at the feeder. Preserve the bend candidate for a hydraulic test with actual bed and gate evidence.

## Limitations

The distance transform measures plan-view clearance. Neither it nor a continuous water photograph identifies navigability, clearance under crossings, gate openings or channel flow. A grid path gives a candidate corridor, not a definitive centerline.

A station hindcast cannot authorize an operational change. No deployment.

## Reproduction

Run quickcheck.py for the compact numerical audit, then use the linked replay guide for the complete computation. The input index distinguishes historical publications, station files and code identities.

## Record history

- 2026-12-29 · Registered hypotheses, calendar and acceptance rules before the calculation.
- 2026-12-29 · Reject a direct snap at the feeder. Preserve the bend candidate for a hydraulic test with actual bed and gate evidence.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/shoreheat-corridor-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/shoreheat-corridor-20261229.json)
