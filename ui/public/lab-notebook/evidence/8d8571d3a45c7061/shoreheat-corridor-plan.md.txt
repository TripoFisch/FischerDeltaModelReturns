# Is a straight snap to the nearest wet triangle plausible?

Does an aerially continuous water route from each Alviso meter to the connected Bay mesh follow the same direction as the nearest wet triangle?

## Design

For each of the two prior image windows, solve a four-neighbor shortest path through the three frozen water masks. Also test mapped shoreline alone and agreement between mapped shoreline and the central water mask. Begin at the nearest eligible pixel within 30 m of the station or report no support. End on the nearest reachable pixel in the full-grid wet footprint at zero level. Require positive depth above 0.1 m and connection to a marine open boundary.

Keep route length, direct projection distance, direction and bottleneck clearance. Use an alternative center-biased path minimizing length times one plus 25 m divided by distance to the nearest dry pixel. Keep the same four-neighbor adjacency and a separate eight-neighbor diagnostic for grid alignment. Do not connect across missing tiles or fill a dry gap. Evaluate the straight line to the prior nearest hydro point on each mask for the fraction beyond mapped water.

## Evidence and decision

Do not create a new connection from proximity alone. A continuous candidate requires support across masks and a plausible bank-following route without an intervening barrier. If there is no agreement or bed information, retain the discrepancy and identify the missing field evidence.

## Calendar and protection

Research-only extension using Sturgeon 2.1.3 and one CPU with a 3 GiB limit on the local Proxmox guest. Use 1 November to 13 December 2016 and 1 March to 12 April 2017, no 2025 or protected field dates, no C97, model or release writes. The Alviso and GEFS records were previously examined. Keep the first trial there separate from Alameda and San Francisco, where thermal observations remain unseen until a method file and decision are frozen. This is a reconstruction using a retrospective weather model. It cannot establish an issued forecast win.

## Limits

The distance transform measures plan-view clearance. Neither it nor a continuous water photograph identifies navigability, clearance under crossings, gate openings or channel flow. A grid path gives a candidate corridor, not a definitive centerline.
