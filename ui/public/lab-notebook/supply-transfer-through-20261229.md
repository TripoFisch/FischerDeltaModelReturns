# Does the target lie between the gauges along the water?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/supply-transfer-through-20261229.html) · Delta salt supply · 2026-12-29 · completed

Only eight of 43 receiving sites lay on a directly supported shortest route between their two donors. The test missed every outside withheld site and still caused losses at connected sites.

## Question

Does requiring the two donors to bracket the receiving site along a channel route prevent false transfers across a fork?

## Method

Use the triangle equality for shortest channel paths on the first frozen map. Require direct or bounded support for passing through the target. Keep unsupported pairs unchanged.

## Measured

Covered, unresolved and excluded station paths, all conductivity comparisons and individual vetoes.

## Results

The frozen network put 33 targets off the shortest path. The limited archive could not settle Middle River and Threemile Slough. Eight targets met the route test. This is a geometric screen on the available gauge pairs.

Eleven of 233 periods changed and eight improved. The regional mean fell from 433.93 to 433.23 µS/cm. Wins against the last reading rose from 96 to 98 of 231. The last-day mean went the other way, from 434.73 to 434.83.

Three whole-period results and 21 overlapping lead comparisons worsened by more than 5%. At Doughty Cut on November 2, error for days three to five rose from 13.97 to 82.24 µS/cm.

The 36 outside withheld periods stayed unchanged. QUAL wins stayed at 14 of 21, with mean error 853.08 µS/cm against 859.41 for QUAL. No matched December conductivity record changed.

## Physics

Having a route through the gauge cannot establish which way the water moved, how long it took or what fraction remained. The nearest two donors can both sit on the same side of a branch.

## Prediction

The reduction in whole-period mean error did not extend to the last day, and none of the six primary receiving sites could test the correction.

## Decision

Reject shortest-route admission as a sufficient transfer test. Keep the archived geometry evidence and leave reports unchanged.

## Limitations

Even a supported geometric route cannot establish the sign or travel time of water flow. The archive preserves only the three closest unheld gauges per station.

## Reproduction

Run python -B supply.py freeze through and python -B supply.py through, then the registered December challenge.

## Record history

- 2026-12-29 · Registered before inspecting the new numerical results.
- 2026-12-29 · Verified shortest paths, unresolved pairs and the separate December transfer. No adjustment was promoted.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/supply-transfer-through-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/supply-transfer-through-20261229.json)
