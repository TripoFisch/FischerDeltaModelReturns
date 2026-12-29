# Which part of the tide changed when Threemile slowed down?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/threemile-exchange-20261228.html) · Bay-Delta river hydraulics · 2026-12-28 · completed

The additional error at Bacon Island was concentrated in the slowly changing salt level.

## Question

Is the downstream cost of the mapped friction experiment isolated to a high tide or to persistent salt delivery?

## Method

After the resistance tests, examine the whole series for all three methods at Threemile, Bacon, Middle, Rio Vista and Emmaton. Split each matched conductivity error into a mean and departures from the mean over non-overlapping 25-hour blocks, including a short tail. Keep the original mask. Split mean directional throughflow at the channel endpoints into positive and negative water volumes. Compare net and gross changes against the original five-minute port records. Repeat the error analysis at Holland Cut. Measure a diagnostic bias using only common timestamps and retain stage and coverage caveats.

## Measured

Account for all valid squared error to relative tolerance 1e-10. Identify which term grew where, with no correction or calibration. Do not infer source attribution or observed mass from simulated discharge and conductivity. The metrics cannot change any selection.

## Results

With mapped friction the median signed water volume through Threemile shifted from −96.2 to −82.7 million m³. At Bacon Island the corresponding volumes were −98.28 and −98.22 million m³.

Across valid Bacon readings the 25-hour mean component of squared conductivity error rose from 63.3 to 73.9 million squared units. The shorter swings changed by less than 0.03 million. Together the components reconcile to the full errors.

## Physics

The result locates an error in time scale. It cannot identify a particular branch as the source.

## Prediction

This diagnostic introduces no candidate.

## Decision

Track individual source waters and salt fluxes through the junctions before changing friction again.

## Limitations

Sturgeon 2.1.3 d4fb95ab plus the earlier guarded Delta restart (research_start.initialize, notebook manifest 84ed5c45). Use all six previous development starts in 2026, August 19, September 3, October 3 and 18 and November 2 at 08 UTC for 336 hours, November 19 at 12 UTC for 332. Use the same issue cutoff, physical clocks and eight stations excluded from the restart. Historical boundaries can be reconstructed after issue. No new real-time skill claims. Do not open the protected reserve. No production change.

These six development dates have been examined before. Apparent gains are descriptive. Sensor locations and provisional readings have uncertainty. No change was deployed.

## Reproduction

Use reproduce.md and receipts.json for the six starts and matching hashes. Recheck the saved comparisons in matched.md. Full numerical runs require the original private packages. The production runner is unnecessary.

## Record history

- 2026-12-28 · Registered before evaluating the new candidate.
- 2026-12-28 · Completed the registered checks on the research guest. Track individual source waters and salt fluxes through the junctions before changing friction again.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/threemile-exchange-20261228.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/threemile-exchange-20261228.json)
