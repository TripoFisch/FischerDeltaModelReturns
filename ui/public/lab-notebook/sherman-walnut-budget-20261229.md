# Which opening actually feeds the modeled tract?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/sherman-walnut-budget-20261229.html) · Bay-Delta water pathways · 2026-12-29 · completed

Nearly all of the modeled exchange in the one compiled reservoir case passes through the western connection.

## Question

A nominal crest does not say whether the connection can carry water on a given day. Which openings move water during the replay?

## Method

Report cumulative flux per face and directional volume alongside the pool inventory, station support and junction elevation from all six original water histories. Locate the first dry and wet intervals. Compare the fitted channel 333 tide with the creek geometry without calling the pool response an independent observation.

## Measured

Diagnostic only with frozen 2026 release inputs. No new use of unverified boundaries.

## Results

In the 332 hours following the November 19 issue, the net connection at node 260 passed about 92.04 million m³ into the pool and 94.43 million out. Node 258 passed 1.53 million in and 0.014 million out. The link at 449 stayed dry. Storage ranged from 2.38 to 9.34 million m³.

Node 260 had nonzero flow in all 3,984 steps. At 258 it occurred in 655. The summed absolute mismatch relative to gross exchange was 3.15 parts per million from archived rounded values. The first five replays had no exchange series to score.

## Physics

The Western Cut dominates the exchange in this one simulation. The compiled state aggregates structures sharing the same node. It cannot resolve the separate flow through each face on that bank.

## Prediction

This is a network accounting check. No independent station observation of the flow at each face was available.

## Decision

Carry the distinction between aggregated outlets and physical openings into the survey. Do not interpret absence in earlier input files as a closed levee.

## Limitations

Use the existing six own-water development cases from August 19, September 3, October 3, October 18, November 2 at 08 UTC and November 19 at 12 UTC in 2026. Keep each original issue cutoff. The first five trace 336 hours and the last traces 332. For reconstruction, historical external forcing can contain information learned later. Do not touch protected cases. The physical control is the guarded initialization at 77abf861, with the same seven-day warm-up and the same 8 of 43 sites excluded from initialization. No competitor output may enter the solution. Cases are reused and their lead periods overlap. The observed times need not be the original delivery times. Site offset, depth, event-related gaps and instrument drift remain possible.

## Reproduction

Use the study guide and pinned inputs. Preserve the case clocks, station exclusions and earlier controls. Recreate intermediate arrays in separate private scratch.

## Record history

- 2026-12-29 · Registered the method and acceptance tests before looking at its results.
- 2026-12-29 · Recorded the results and the decision. No deployed settings changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/sherman-walnut-budget-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/sherman-walnut-budget-20261229.json)
