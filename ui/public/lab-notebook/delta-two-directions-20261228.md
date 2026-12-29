# Does an error persist through opposite currents?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-two-directions-20261228.html) · Bay-Delta river hydraulics · 2026-12-28 · completed

Demanding directional agreement weakened the salt restart.

## Question

Can a more representative pre-issue discrepancy avoid following a single bad tide or instrument?

## Method

Separately check signed residuals during positive and negative throughflow, with each direction sampled in both of two consecutive 12.5-hour periods before issue. Use configured ungrouped anchor instruments only. Preserve all existing stretch checks and missingness. Compare the minimum same-sign directional change against balancing the two direction means and against a flow-weighted correction. Require at least three readings in each bin before changing any valid assessment. Do not read held stations, retrospective daily statistics or post-issue flow.

## Measured

Require reductions for the full and excluded whole-window mean percentage error, no loss of QUAL wins at five and fourteen days and all existing broad gates. Require correct signed inventory ledger. Rerun every geometry surviving the screening checks across six dates. Keep forcing and observation masks fixed. Check finite nonnegative tracer and relative transport residual below 1e-6. Reject any supported conductivity RMSE loss above 5 percent on any of seven intervals, fewer wins against holding for all or excluded gauges, or higher mean or median paired percentage RMSE on whole or week two. Use 24 or more readings and compare all 43 stations. Require no discharge RMSE loss above 5 percent at the four sites or more than 15 minutes worse median reversal timing. No tuning to failed windows.

## Results

The same-sign rule raised the mean relative error by 1.30%. Wins against a held value fell from 96 to 91 and against QUAL from 14 to 13.

Balancing directions raised error 0.0033% and weighting by discharge raised it 0.0448%. Neither gained a whole-period QUAL win.

## Physics

Different flow directions can carry different water masses. Requiring agreement may discard information.

## Prediction

All three missed the whole-network criterion.

## Decision

Reject all three direction-based corrections.

## Limitations

Sturgeon 2.1.3 d4fb95ab plus the earlier guarded Delta restart (research_start.initialize, notebook manifest 8d4000f2). Use all six previous development starts in 2026, August 19, September 3, October 3 and 18 and November 2 at 08 UTC for 336 hours, November 19 at 12 UTC for 332. Use the same issue cutoff, physical clocks and eight stations excluded from the restart. Historical boundaries can be reconstructed after issue. No new real-time skill claims. Do not open the protected reserve. No production change.

These development windows have been examined before. Sensor locations and provisional readings carry uncertainty. Historical forcing can include reconstructed values. No change was deployed.

## Reproduction

Use reproduce.md and receipts.json for run order and input hashes. See matched.md for station support. Full hydraulic and transport reruns need the original private packages.

## Record history

- 2026-12-28 · Registered before evaluating the new candidate.
- 2026-12-29 · Closed the record after the research guest checks. Reject all three direction-based corrections.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-two-directions-20261228.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-two-directions-20261228.json)
