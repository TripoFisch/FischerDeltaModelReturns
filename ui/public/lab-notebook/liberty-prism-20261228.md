# How much of Liberty Island can fill on each tide?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/liberty-prism-20261228.html) · Bay-Delta river hydraulics · 2026-12-28 · completed

The island outline and the original stage-area curve describe different parts of the floodplain.

## Question

How does the existing stage-area curve compare with mapped depressions and connected flooded ground?

## Method

Use the frozen single opening at node 322 and 10 m DWR terrain inside the pinned outline. Compare inundation by elevation alone, minimum four-neighbor sill path from the opening, in-phase area from gravity-wave travel time and a connected curve retaining the old floodplain beyond the mapped footprint. Match starting volume by adjusting only the deep part when feasible. Check coverage, opening distance, monotonicity, original and new stage areas, tidal prism and sensitivity to the mapped boundary.

## Measured

Geometry only. Reject disconnected seed, missing coverage over 5 percent, an unmatched initial inventory, non-monotone or non-finite curve or evidence of an implausible datum. Do not turn a static water outline into a high-water boundary without a separate check.

## Results

The terrain covers 128,492 cells. All but four have a path across the terrain to the modeled opening. Retaining the outer fringe put the new low-to-high volume between 18.87 and 19.07 million m³. The original gives 19.97 million m³.

The nearest low-water entrance pixel was 121 m from node 322. Matching initial volume by rescaling the deep part required factors of 2.19, 10.53 and 10.77.

## Physics

The static outline misses higher ground. This check cannot establish the number of real openings.

## Prediction

This is a physical screen only.

## Decision

Reject the stretched deep curve. Pass the active area curves to the separate inventory check.

## Limitations

Sturgeon 2.1.3 d4fb95ab plus the earlier guarded Delta restart (research_start.initialize, notebook manifest 84ed5c45). Use all six previous development starts in 2026, August 19, September 3, October 3 and 18 and November 2 at 08 UTC for 336 hours, November 19 at 12 UTC for 332. Use the same issue cutoff, physical clocks and eight stations excluded from the restart. Historical boundaries can be reconstructed after issue. No new real-time skill claims. Do not open the protected reserve. No production change.

These six development dates have been examined before. Apparent gains are descriptive. Sensor locations and provisional readings have uncertainty. No change was deployed.

## Reproduction

Use reproduce.md and receipts.json for the six starts and matching hashes. Recheck the saved comparisons in matched.md. Full numerical runs require the original private packages. The production runner is unnecessary.

## Record history

- 2026-12-28 · Registered before evaluating the new candidate.
- 2026-12-28 · Completed the registered checks on the research guest. Reject the stretched deep curve. Pass the active area curves to the separate inventory check.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/liberty-prism-20261228.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/liberty-prism-20261228.json)
