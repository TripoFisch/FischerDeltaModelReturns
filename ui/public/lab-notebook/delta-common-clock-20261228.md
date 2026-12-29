# Does a common internal clock stabilize unrelated reaches?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-common-clock-20261228.html) · Bay-Delta river hydraulics · 2026-12-28 · completed

Smaller time steps failed to make a silent opening harmless.

## Question

At equal 5-minute forcing can shorter internal intervals keep the model independent of silent ports?

## Method

Using a diagnostic branch of the same integrator, require one bisection for every external 300-second step and retain the normal adaptive fallback at smaller intervals. Keep exactly the same interpolation of external operations, run and log the pair with original tolerance. Repeat with a minimum of four substeps as a refinement check if this fails and the model remains viable. Keep all integrated water and tracer ledgers and actual step intervals.

## Measured

No adoption unless both numerical controls reproduce within 1e-5 relative in every window, physical conservation holds, control and alternative converge on refinement, and the original broad temporal, withheld, flow and QUAL checks pass. A clock improvement is not evidence of a new connection. Rerun every geometry surviving the screening checks across six dates. Keep forcing and observation masks fixed. Check finite nonnegative tracer and relative transport residual below 1e-6. Reject any supported conductivity RMSE loss above 5 percent on any of seven intervals, fewer wins against holding for all or excluded gauges, or higher mean or median paired percentage RMSE on whole or week two. Use 24 or more readings and compare all 43 stations. Require no discharge RMSE loss above 5 percent at the four sites or more than 15 minutes worse median reversal timing. No tuning to failed windows.

## Results

The half-step matched none of six controls. With four subdivisions, three of six met the relative tolerance. The worst difference rose from 904.73 to 989.10 µS/cm.

The quarter step increased mean station-relative error by 0.266%, lost a hold win and raised whole-window error by 6.40% at Tom Paine Slough in September.

## Physics

The time grid changed which solution the iteration followed. A shorter grid did not repair the one-way outlet.

## Prediction

The finer clock cost more and failed both numerical and network tests.

## Decision

Reject uniform subdivision as a cure. Retain the explicit outlet-law tests.

## Limitations

Sturgeon 2.1.3 d4fb95ab plus the earlier guarded Delta restart (research_start.initialize, notebook manifest 8d4000f2). Use all six previous development starts in 2026, August 19, September 3, October 3 and 18 and November 2 at 08 UTC for 336 hours, November 19 at 12 UTC for 332. Use the same issue cutoff, physical clocks and eight stations excluded from the restart. Historical boundaries can be reconstructed after issue. No new real-time skill claims. Do not open the protected reserve. No production change.

These development windows have been examined before. Sensor locations and provisional readings carry uncertainty. Historical forcing can include reconstructed values. No change was deployed.

## Reproduction

Use reproduce.md and receipts.json for run order and input hashes. See matched.md for station support. Full hydraulic and transport reruns need the original private packages.

## Record history

- 2026-12-28 · Registered before evaluating the new candidate.
- 2026-12-29 · Closed the record after the research guest checks. Reject uniform subdivision as a cure. Retain the explicit outlet-law tests.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-common-clock-20261228.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-common-clock-20261228.json)
