# Does replacing the water remove an old measurement's influence?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-renewal-response-20261228.html) · Delta salinity · 2026-12-28 · completed

A moving estimate of water replacement kept all gauge predictions nonnegative.

## Question

A mean error at issue belongs to the water still in the channel. It should fade faster as a channel drains.

## Method

Apply delta-phase-evidence eligibility. Use the ratio between the last measured 25-hour mean and the first modeled 25-hour mean. Blend that multiplicative factor back to one using the accumulated modeled throughflow divided by current volume, with an exponential under complete mixing or a linear cutoff after displacing one volume. Also track the exact part of a uniformly distributed initial volume surviving both exits, with no return, using continuity in channel volume coordinates. Use no gauge history after issue.

## Measured

Apply delta-phase-evidence and require at least 97 hold wins on the 231 supported inputs and no loss at five or fourteen days against QUAL. A point prediction experiment only, never an alteration to salt budgets.

## Results

The complete mixing, displaced-volume and surviving-water approaches lowered paired mean error 0.612%, 0.307% and 0.401%. They won 98, 97 and 97 times in 231 comparisons with holding.

At Union Island in October, the worst short-interval losses were 14.30%, 7.87% and 8.13%. Changes never reached the eight excluded sites.

## Physics

Water leaving a reach can dilute a previous concentration discrepancy. The gauge estimate also inherits error from the initial reading.

## Prediction

A full multiplicative correction still exceeded the 5% limit.

## Decision

Reject the three unrestricted changes.

## Limitations

Sturgeon 2.1.3 d4fb95ab plus the earlier guarded Delta restart (research_start.initialize, notebook manifest 8d4000f2). Use all six previous development starts in 2026, August 19, September 3, October 3 and 18 and November 2 at 08 UTC for 336 hours, November 19 at 12 UTC for 332. Use the same issue cutoff, physical clocks and eight stations excluded from the restart. Historical boundaries can be reconstructed after issue. No new real-time skill claims. Do not open the protected reserve. No production change.

These development windows have been examined before. Sensor locations and provisional readings carry uncertainty. Historical forcing can include reconstructed values. No change was deployed.

## Reproduction

Use reproduce.md and receipts.json for run order and input hashes. See matched.md for station support. Full hydraulic and transport reruns need the original private packages.

## Record history

- 2026-12-28 · Registered before evaluating the new candidate.
- 2026-12-29 · Closed the record after the research guest checks. Reject the three unrestricted changes.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-renewal-response-20261228.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-renewal-response-20261228.json)
