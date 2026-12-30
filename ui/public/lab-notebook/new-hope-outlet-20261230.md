# Can mapped drainage routes and finite pumping explain the New Hope retreat?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/new-hope-outlet-20261230.html) · Bay-Delta water pathways · 2026-12-30 · completed

The 1986 retreat is consistent in scale with a large emergency pumping effort elsewhere in the Delta. No mapped ditch on the active ground has verified direction to a named receiver.

## Question

What part of New Hope could reach a documented receiving water through mapped ditches, and would bounded emergency drainage reproduce the recession?

## Method

The open 1986 event only. Use the corrected source grid convention and reproduce the three Landsat occupancy tests and 3DEP volumes on alternating kilometre tiles. Keep the earlier studies intact. Obtain USGS flow direction and names over exactly the earlier geometry. Require type 336 and direction with digitization for the main trace. Count active exits to the exterior separately from interior holes, and require explicit contact to a named Mokelumne River or Beaver Slough feature for a receiver-supported trace. Never bridge unsupported gaps or identify an irrigation line as an operating drain. Bound alternatives by allowing unknown directions both ways and by treating every ditch pixel as an ideal receiver.

Check whether surveyed high ground on the drainage route could retain water. Contrast ideal removal at all mapped contacts with restricted contact and with a minimum pass constraint along the routes. Retain the earlier single-low-point and all-ditch controls for comparison. Distinguish open geometric limits and powered lift possibilities without assuming historical pump locations or operation.

Hold the 21 March volume from training cells. Use the independently documented 2004 Jones Tract sustained and early maximum discharge rates of 300 and 780 cubic feet per second as constant, whole-system capacity stress tests. No assumption that New Hope had these pumps. Limit removal to accessible water and test on opposite tiles for 6 and 22 April and the May tail, both spatial directions. Also compare the prior linear volume control using 22 April training cells, with and without a finite rate cap. Do not route inferred releases or alter current water or mass.

## Measured

Record direction support, endpoint and boundary evidence, elevation constraints, line access, minimum stranded volume and required versus available removal. Retain unknowns and adverse changes. Check balance within 0.0001 cubic metres plus 1e-9 relative. Verify directed, disconnected and capacity test cases. Recompute common-support wet and dry errors after the longitude correction and repeat the stricter observed 90 percent sensitivity. Compare only on identical cell supports.

Require unambiguous receiving path, accessible endpoint storage, fewer errors in both spatial tests on 6 April and no aggregate losses on 22 April or stricter observations before treating a route as promising. Stop on incomplete IDs, changed source geometry or unsupported timing. No defaults or promotion without independent operating and stage evidence.

## Results

The new USGS responses matched all 1,933 earlier features and their geometries. The corrected grid had 636 canal or ditch segments touching active ground. Their flow directions were all uninitialized. There were 172 geometric crossings to the exterior and another 33 at internal holes.

Only four exterior ditch endpoints intersected unnamed water polygons also crossed by a named river or slough line. Even allowing flow both ways, the lowest surveyed route to these rose to 3.36 m against a March equivalent surface of 1.70 to 1.73 m. Allowing ideal lift after the last crossing still stranded about 7.04 million cubic metres against an April estimate of 3.01 to 3.14 million.

The two spatial tests implied an average net storage loss of 303 and 309 cubic feet per second. Requiring the stricter observed water label gave 257 and 260. These are equivalent losses over the modeled ground. No measured discharge is available.

Before imposing ditch restrictions, the sustained 300 cubic feet per second rate documented at Jones Tract in 2004 produced 100 errors among 2,755 cells on 6 April and 161 among 3,024 on 22 April. The interpolation using both endpoint images gave 98 and 153. Applying the 780 cubic feet per second peak continuously left the modeled land dry by 6 April, missing 1,763 wet cells.

At the sustained rate, unrestricted ditch contacts gave 100 and 179 mistakes. Limiting removal to terrain paths with lift after the final crossing gave 312 and 1,217. With stricter observations even the common-surface 300 case lost on 6 April, with 271 errors against 204.

Two offline reruns reproduced all four reports. Independent tests covered 288 directed thresholds, 240 terrain thresholds, 800 water budgets and 320 capacity comparisons. Perturbing the later training labels left all 16 common-surface constant-rate comparisons unchanged.

## Physics

A net volume loss can be approximately right while the water remains in the wrong depressions. A powered outlet and the upstream ditches that feed it can impose different constraints on stored water.

## Prediction

Historical sensitivity only. The interpolation uses a later image. The independent-rate common-surface calculation starts from the March footprint and has no issued forecast claim.

## Decision

Withhold pump and ditch routing. Seek historical intake locations, crossing elevations, water levels and operating records before connecting drainage or assigning rates. Leave all defaults and imposed farm returns unchanged.

## Limitations

The USGS terrain and lines describe modern conditions. A terrain ridge may hide a pipe or culvert. There is no evidence tying the four indirect endpoints to any 1986 pumping station.

Jones Tract provides engineering-scale scenarios from a different flood, location and year. Actual New Hope operations, outlet heads and contributions from infiltration or other routes remain unknown.

This study used previously opened images only. All comparisons use the corrected ground projection. The spatial sample differs from the original 2.1.4 analysis.

## Reproduction

Use the documented original event and line caches. Retrieve the public direction attributes and receiving polygons separately and verify all geometry hashes.

Run verify.py offline with the three caches. The replay guide explains all controls, temporal limitations, coverage changes and source records.

## Record history

- 2026-12-30 · Registered direction, elevation, cross-tract rate controls and spatial tests before new source queries and flood calculations.
- 2026-12-30 · Completed the connectivity and finite removal checks, including failed controls and two full offline replays. No decision changed the operating model.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/new-hope-outlet-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/new-hope-outlet-20261230.json)
