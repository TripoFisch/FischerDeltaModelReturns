# Can recent tidal swings explain a gauge without suppressing real changes?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-phase-evidence-20261228.html) · Delta salinity · 2026-12-28 · completed

The influence of the initial reading should shrink as the water moves.

## Question

A constant reading can lock in an unrepresentative tidal phase. The forecast may carry useful swings even if its background level is wrong.

## Method

At eligible inputs only, reconstruct a mean, variance and latest value from the last aligned 25 hours. Require at least 24 pairs over 18 hours with the latest observation no older than one hour. Predict changes relative to that measured mean, preserving the modeled within-block swing. Test replacing the level entirely, a first-order relaxation to the modeled mean over one 25-hour cycle, and an initial constant mean discrepancy that decays as the modeled water is replaced, using the issue-day ratio of volume to outgoing flux. Freeze mechanisms before evaluation.

## Measured

Apply delta-forecast-components including seven intervals, no use of withheld observations, finite nonnegative EC before display and identical scores at unsupported sites. Require at least 97 wins. Historical point estimates only. No adjustment of physical transport.

## Results

Maintaining the last tidal level won 112 of 231 against holding, while one-day relaxation won 100 and fixed residence time won 98. Their worst increases across horizons were 724%, 39.6% and 15.8%.

Estimated residence time cut mean relative errors 0.647%. It still produced 15 negative predictions before clipping and failed at Undine Road. The other two had 2,029 and 86 negative values.

## Physics

Adding a fixed offset can exceed the water's concentration as the channel freshens.

## Prediction

All three failed the physical or error limits. Changes were confined to input-site estimates.

## Decision

Reject additive corrections. Test variation in water renewal and a multiplicative estimate.

## Limitations

Sturgeon 2.1.3 d4fb95ab plus the earlier guarded Delta restart (research_start.initialize, notebook manifest 8d4000f2). Use all six previous development starts in 2026, August 19, September 3, October 3 and 18 and November 2 at 08 UTC for 336 hours, November 19 at 12 UTC for 332. Use the same issue cutoff, physical clocks and eight stations excluded from the restart. Historical boundaries can be reconstructed after issue. No new real-time skill claims. Do not open the protected reserve. No production change.

These development windows have been examined before. Sensor locations and provisional readings carry uncertainty. Historical forcing can include reconstructed values. No change was deployed.

## Reproduction

Use reproduce.md and receipts.json for run order and input hashes. See matched.md for station support. Full hydraulic and transport reruns need the original private packages.

## Record history

- 2026-12-28 · Registered before evaluating the new candidate.
- 2026-12-29 · Closed the record after the research guest checks. Reject additive corrections. Test variation in water renewal and a multiplicative estimate.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-phase-evidence-20261228.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-phase-evidence-20261228.json)
