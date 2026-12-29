# Where did the water sampled yesterday end up?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-reconstructed-parcels-20261228.html) · Bay-Delta river hydraulics · 2026-12-28 · completed

Moving measured parcels with the tide barely changed the initial field.

## Question

Can the tide just before issue locate a useful salt front while preserving the original inventory?

## Method

After the guarded initialization, use pre-issue five-minute discharge and water volume to move each prior measured parcel label through its own station channel in volume coordinates. Discard it at the first exit, with no re-entry, and reject unsupported or single-pass cells. Use only configured gauge channels OH4, VCU, DSJ, FAL and fallback 117 when active. Compare within supported cells against the issue profile. Move only the signed median mismatch outside the existing 3% or 5 µS/cm allowance. Center on supported wet volume and apply one common limiter to stay nonnegative and within the joint model and measurement range. Test a stricter two-pass mask, full prior-hour coverage in two or more distinct hours, and a no-op control. No pool, junction or gauge inventory changes.

## Measured

Check support separately from skill. Require cell mass conservation to 1e-10 relative for every channel. Require lower all-site whole mean percentage error with no increase across withheld gauges and no lost QUAL wins at five or fourteen days. Evaluate anchor location and measurement uncertainty if successful. Rerun every geometry surviving the screening checks across six dates. Keep forcing and observation masks fixed. Check finite nonnegative tracer and relative transport residual below 1e-6. Reject any supported conductivity RMSE loss above 5 percent on any of seven intervals, fewer wins against holding for all or excluded gauges, or higher mean or median paired percentage RMSE on whole or week two. Use 24 or more readings and compare all 43 stations. Require no discharge RMSE loss above 5 percent at the four sites or more than 15 minutes worse median reversal timing. No tuning to failed windows.

## Results

Both pass-count and hour-count filters left four starts untouched. Only the two November starts moved, with peak changes about 0.165 and 0.080 µS/cm.

The whole mean percentage error fell about 0.00000021%. Wins stayed at 14 of 21 against QUAL and 96 of 231 against holding.

## Physics

In-channel trajectories preserve total inventory but discard most observations after a boundary crossing.

## Prediction

The nominal improvement is too small to support a physical interpretation.

## Decision

Test sensitivity before giving this restart any weight.

## Limitations

Sturgeon 2.1.3 d4fb95ab plus the earlier guarded Delta restart (research_start.initialize, notebook manifest 8d4000f2). Use all six previous development starts in 2026, August 19, September 3, October 3 and 18 and November 2 at 08 UTC for 336 hours, November 19 at 12 UTC for 332. Use the same issue cutoff, physical clocks and eight stations excluded from the restart. Historical boundaries can be reconstructed after issue. No new real-time skill claims. Do not open the protected reserve. No production change.

These development windows have been examined before. Sensor locations and provisional readings carry uncertainty. Historical forcing can include reconstructed values. No change was deployed.

## Reproduction

Use reproduce.md and receipts.json for run order and input hashes. See matched.md for station support. Full hydraulic and transport reruns need the original private packages.

## Record history

- 2026-12-28 · Registered before evaluating the new candidate.
- 2026-12-29 · Closed the record after the research guest checks. Test sensitivity before giving this restart any weight.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-reconstructed-parcels-20261228.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-reconstructed-parcels-20261228.json)
