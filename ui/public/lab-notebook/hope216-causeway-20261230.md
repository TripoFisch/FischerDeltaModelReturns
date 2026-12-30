# Does an independently mapped crossing divide the observed water surface?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/hope216-causeway-20261230.html) · Bay-Delta water pathways · 2026-12-30 · completed

The largest observed step is displaced from the I-5 alignment.

## Question

Do two flight strips agree on a water-level step across an actual road or levee crossing near the Woodland station?

## Method

Inventory NLD and public Census TIGERweb road alignments intersecting the 3.0 by 1.98 km footprint. Use named Interstate, US or state highway crossings only. Retain parallel carriageways together. Select the east-west highway closest to the gauge in map distance before scoring. Stop if no georeferenced crossing spans the mapped floodway. Do not infer a road opening, bridge, breach or culvert.

Use the fixed 100 m cells from the previous plane test. Compare opposite-side medians from each flight independently. Keep only paired 100 m west-east columns sampled on both sides at distances up to 500 m from the structure. Exclude 50 m beside its centre. Repeat at 250 m, then displace the centre by 300 m to each side as controls. Check the magnitude against the station discrepancy. Evaluate stage placement by transferring side medians in each direction against a constant surface, a free plane and the earlier fixed middle partition.

## Measured

Require at least three paired columns on both flights, median north-minus-south above 0.12 m on both flights and larger than the shifted partitions, lower held-flight median absolute error than all three controls, and sensitivity to the shorter pairing distance. Without adequate paired support preserve only the map context.

## Results

The independently mapped I-5 and State Route 16 alignment crosses all 30 sampled columns. At the gauge longitude its centre lies about 478 m south of the station.

Within 250 m of the alignment the two strip medians across paired columns were only 5.2 and 2.2 cm. Moving the partition 300 m north produced about 49 and 54 cm, but only five and one columns remained.

A highway partition missed the other strip by 8.25 and 6.75 cm, against 6.0 and 4.7 cm at the fixed mid-window partition.

## Physics

The absolute difference between all northern and southern points overstates the localized step across the highway. Comparing within the same map column matters.

## Prediction

These map coordinates locate a candidate independently of the laser heights. The inspection remains confined to one historical event.

## Decision

Reject the attribution to the interstate. Check other crossing types without optimizing a partition against heights.

## Limitations

A road map cannot specify hydraulic openness or energy loss. Modern structures may differ from 2019. A nearby difference in water surface does not by itself establish a causal mechanism. Earlier exploration of the row profile motivated this test.

The second flight has limited coverage around the displaced line. A centre line cannot specify the active submerged section.

## Reproduction

Use the Woodland archive and earlier Woodland inputs described in the field guide. Keep raw observations outside the source tree. Pin the input versions and use the listed Python environment.

From the repository root run python -B tools/validation/hope216_margin_20261230/verify216.py STUDY_CACHE EARLIER_ROOT with network access disabled. The verifier replays the unchanged controls and checks all study results.

## Record history

- 2026-12-30 · Registered 2026-12-30T16:13:50.822226+00:00 before examining new evidence.
- 2026-12-30 · Completed 2026-12-30T16:21:14.933261+00:00. The common offline replay verified the source and results against preserved inputs. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/hope216-causeway-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/hope216-causeway-20261230.json)
