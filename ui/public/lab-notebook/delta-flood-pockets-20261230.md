# Do apparent islands of water need connecting?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-flood-pockets-20261230.html) · Bay-Delta water pathways · 2026-12-30 · completed

Retaining independently visible water pockets cut disagreement from 13.18% to 7.74%. Diagonal contact alone did almost nothing. The advantage over unconstrained placement was small.

## Question

Can narrower connections or separate persistent pools preserve the repeatable flood pattern?

## Method

Allow diagonal pixel adjacency or start independent water components where every valid historical comparison found water, retaining a minimum of two measurements.

## Measured

Compare identified water, newly created connectors and missed floodwater with the earlier unrestricted and upstream-only ranks. Keep equal estimated total area.

## Results

For locations wet in at least two clear training observations and never seen dry, independent pools missed 7.74% compared with 13.18% for a single inlet and 7.80% for free ordering. Stricter repeated-water support produced the same errors. Against the 80% clear sample the pool result was 9.06% versus 9.13% unrestricted.

Of 2,296 pool pixels without a four-way path to the inlet, 1,666 were visibly wet. The separate diagonal-connection test missed 13.18%. Counting corner touches alone did not explain the gain.

Adding every clear training photograph reduced persistent starting cells from 1,845 to 213 for 2006 and 2,717 to 267 for 2011. Despite this large change the placement error was 7.93%, slightly worse than the unrestricted 7.89% using those images. The pool rule also worsened one measured day by one cell versus the restricted training map.

## Physics

Retained wet locations explain more of the spatial error than allowing diagonal adjacency. Field confirmation of isolation and local storage is still missing.

## Prediction

Historical floodway diagnostic only. No operational or forecast score changed.

## Decision

Keep the repeated-water hypothesis for an independent survey or volume test. No operating, display or model defaults change.

## Limitations

Flood-season images overstate the evidence of permanent water. The first and second winters do not supply a stable estimate of the extent of separate pools.

The candidate adds locations to an equal-area ordering. It assigns no water supply, depth, discharge or storage. Alternative labels share the same optical measurement.

## Reproduction

Follow README.md in tools/validation/delta_flood_drainage_20261230. Fetch the station and image windows, then run verify.py offline. The complete acquisition cache remains outside the repository. The numerical replay matched all eight result files.

## Record history

- 2026-12-30 · Registered after finding that the north-only front missed repeatable isolated water, before testing either alternative.
- 2026-12-30 · Completed the registered study and repeated the shared diagnostics offline. All 1,531 count checks passed. No operating assumptions changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-flood-pockets-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-flood-pockets-20261230.json)
