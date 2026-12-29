# Can short gaps in the gauge record erase the benefit?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-instrument-downtime-20261228.html) · Delta salinity · 2026-12-28 · completed

Short historical reporting gaps did not overturn the point-method result.

## Question

The timing of a missing reading may matter more than the total count. An hour of missing data during a tidal peak can move the prior estimate.

## Method

Remove each consecutive hour from the pre-issue 25 hours of one reporting channel in turn with the physical control and all target readings fixed. Include both instruments on any shared channel. Reapply the coverage and freshness rules. Repeat with an entire consecutive quarter of the record absent. Analyze both previously retained point methods. Do not use this evidence to change the geometry.

## Measured

Apply all the point uncertainty rules on every sensor and timing combination. If an input gap fails the same rules, do not recommend unqualified use in the field. Keep a report of every failure, its horizon and loss. No alteration of input observations.

## Results

Each method survived 850 single-hour and 136 quarter-record deletions, across 34 input channels.

Largest losses were 2.18% and 2.26%, respectively, for displacement and tracked water. Union Island was sensitive to the timing of a gap.

## Physics

The exercise changed the observation estimate only. It did not recompute a new physical history for each outage.

## Prediction

The gap results are conditional on the same guarded water and unchanged future measurements.

## Decision

Retain the fallback and minimum data requirements for research.

## Limitations

Sturgeon 2.1.3 d4fb95ab plus the earlier guarded Delta restart (research_start.initialize, notebook manifest 8d4000f2). Use all six previous development starts in 2026, August 19, September 3, October 3 and 18 and November 2 at 08 UTC for 336 hours, November 19 at 12 UTC for 332. Use the same issue cutoff, physical clocks and eight stations excluded from the restart. Historical boundaries can be reconstructed after issue. No new real-time skill claims. Do not open the protected reserve. No production change.

These development windows have been examined before. Sensor locations and provisional readings carry uncertainty. Historical forcing can include reconstructed values. No change was deployed.

## Reproduction

Use reproduce.md and receipts.json for run order and input hashes. See matched.md for station support. Full hydraulic and transport reruns need the original private packages.

## Record history

- 2026-12-28 · Registered before evaluating the new candidate.
- 2026-12-29 · Closed the record after the research guest checks. Retain the fallback and minimum data requirements for research.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-instrument-downtime-20261228.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-instrument-downtime-20261228.json)
