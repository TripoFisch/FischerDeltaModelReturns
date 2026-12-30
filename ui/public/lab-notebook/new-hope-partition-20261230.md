# Can stranded pools explain the missing and excess floodwater at New Hope?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/new-hope-partition-20261230.html) · Bay-Delta water pathways · 2026-12-30 · completed

Isolated depressions left more than twice the water volume inferred from the 22 April 1986 image. Restricting drainage to four low points also failed.

## Question

At identical total water volume, does retaining water behind intervening high ground improve the 6 April 1986 shoreline?

## Method

Reuse only the open 1986 Landsat and modern terrain receipts from the earlier event study, with the published cell convention. Reproduce the fine common-stage control and its alternating kilometre tiles. Infer equivalent common volumes from training tiles on 21 March and 22 April. Interpolate volume, never measured labels, for the 6 April test on opposite tiles. Repeat in reverse. This is a retrospective diagnostic with future information.

Trace each terrain pixel to the lowest surveyed point in the largest terminal lowland through the lowest possible connecting saddle. No local loss while isolated. Bound alternatives by using lows in the four largest terminal lowlands, then all present mapped interior waterway lines plus the first low point. These are geometry tests only. Use face adjacency and repeat with diagonal contacts. No assumed pump locations, rates, operating dates, calibrated retention coefficient or changes to defaults.

## Measured

Compare same-volume missed and excess water marks and wet footprint overlap at 6 and 22 April. Report whether the requested volume is physically attainable and preserve any stranded storage floor. Compare the floor with the 8 and 24 May observed remnant. Check strict majority water and the earlier 90 percent label stress separately. Report results even on failures.

Require exact volume closure within 0.0001 cubic metres plus 1e-9 relative. Check disconnected, flat and saddle controls and unchanged earlier error counts. Require fewer primary 6 April errors in both spatial directions, no loss in pooled 22 April or 90 percent scores, feasible endpoints and a stable sign under alternate adjacency before treating retention as promising. Never install a drainage route from these data.

## Results

The two spatial tests inferred 3.11 and 3.05 million cubic metres on 22 April. With only one low point accessible, at least 7.04 and 7.03 million remained. The deficits in accessible water were 3.92 and 3.99 million cubic metres.

With four low points, the minimum remaining volumes fell to 1.66 and 4.18 million cubic metres. A small difference in estimated level changed which four depressions were largest. One test still could not reach the requested volume.

On 6 April, the common surface missed 103 wet or dry marks among 2,776. One low point missed 317 and four missed 193. Allowing diagonal paths gave 318 and 192. Four ideal drainage locations still left 778 wet marks on 24 May. None coincided with the 11 measured marks.

The display line layer touched no active interior terrain sample. No additional waterway comparison was possible from it. All 312 synthetic threshold tests passed. Every feasible storage inversion closed within 0.00000001 cubic metres.

## Physics

A low area can retain water when its route to the main pool rises above the water surface. The modeled divides leave far too much isolated water if no other losses operate.

## Prediction

Historical reconstruction only. The 6 April comparison uses a later image. No forecast score or operating result.

## Decision

Reject restricted access to one or four terrain minima as the explanation. Check a separate public canal inventory before any drainage changes.

## Limitations

Modern terrain, incomplete district coverage, unresolved culverts, infiltration and evaporation can all affect the inferred imbalance. The hypothetical receiving points do not locate real pumps.

Only the previously opened event was used. The comparison covers the published 2.1.4 ground cells. It does not establish historical discharge or a whole-district water budget.

## Reproduction

Run study.py with the event cache. Verify the equivalent volumes, minimum possible storage, unresolved endpoints and both adjacency rules against the registered plan.

The replay guide documents the shared controls, sources and limitations. The first two experiments have a separate offline verification receipt.

## Record history

- 2026-12-30 · Registered before evaluating the partition candidates. No model decision.
- 2026-12-30 · Completed and checked the historical comparisons on the research guest. No settings promoted.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/new-hope-partition-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/new-hope-partition-20261230.json)
