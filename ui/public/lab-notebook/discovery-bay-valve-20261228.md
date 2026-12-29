# Does an opening with one permitted direction cause unrelated salt errors?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/discovery-bay-valve-20261228.html) · Bay-Delta river hydraulics · 2026-12-28 · completed

Solving the one-way opening as two simultaneous constraints removed both backflow and the distant numerical disturbance.

## Question

The nominal solves repeatedly cut time steps near Discovery Bay. Can the original hydraulic law be solved without choosing the allowed branch from a stale discharge sign?

## Method

Identify free orifices with exactly one nonzero direction. Treat permitted discharge and the corresponding pressure loss minus head as a complementary pair. On the frozen network replace only the residual and Jacobian for these rows. Use the smaller of the two normalized arguments as the equation, at reference head 1 m. Keep every coefficient, invert, volume, clock, operation and original Newton tolerance. Test exact unidirectional roots, forbidden flow, null head, signs and derivatives before replay. Compare unedited and closed Liberty layouts, clock diagnostics and all gauges.

## Measured

Pass only if both layouts agree to 1e-5 relative in all six runs for water, volume and conductivity without new adverse gate switches, and if the opening passes its updated endpoint law. Require time-subdivision improvement or no increase on all starts, broad evidence, and no head-to-head losses before any recommendation. Do not infer real-world check-valve behavior from this software test. Rerun every geometry surviving the screening checks across six dates. Keep forcing and observation masks fixed. Check finite nonnegative tracer and relative transport residual below 1e-6. Reject any supported conductivity RMSE loss above 5 percent on any of seven intervals, fewer wins against holding for all or excluded gauges, or higher mean or median paired percentage RMSE on whole or week two. Use 24 or more readings and compare all 43 stations. Require no discharge RMSE loss above 5 percent at the four sites or more than 15 minutes worse median reversal timing. No tuning to failed windows.

## Results

In 36,288 original five-minute endpoints, 33 had normalized constraint error above 0.0001. Two had forbidden flow, up to 0.1624 m³/s. Both counts fell to zero. External steps requiring retries fell from five to one.

The closed-layout test passed on all six starts, with no gate-setting changes. The largest EC difference fell from 576.84 to below 0.0000001 µS/cm.

## Physics

Open flow obeys the original pressure loss. An adverse head admits zero flow. A semismooth minimum equation enforces both without editing accepted fluxes.

## Prediction

Whole-period all-site mean relative RMSE rose about 0.00046%, outside the strict improvement gate. QUAL and holding counts stayed unchanged.

## Decision

Retain the minimum residual for controlled research runs. Keep the release solver unchanged.

## Limitations

Sturgeon 2.1.3 d4fb95ab plus the earlier guarded Delta restart (research_start.initialize, notebook manifest 8d4000f2). Use all six previous development starts in 2026, August 19, September 3, October 3 and 18 and November 2 at 08 UTC for 336 hours, November 19 at 12 UTC for 332. Use the same issue cutoff, physical clocks and eight stations excluded from the restart. Historical boundaries can be reconstructed after issue. No new real-time skill claims. Do not open the protected reserve. No production change.

These development windows have been examined before. Sensor locations and provisional readings carry uncertainty. Historical forcing can include reconstructed values. No change was deployed.

## Reproduction

Use reproduce.md and receipts.json for run order and input hashes. See matched.md for station support. Full hydraulic and transport reruns need the original private packages.

## Record history

- 2026-12-28 · Registered before evaluating the new candidate.
- 2026-12-29 · Closed the record after the research guest checks. Retain the minimum residual for controlled research runs. Keep the release solver unchanged.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/discovery-bay-valve-20261228.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/discovery-bay-valve-20261228.json)
