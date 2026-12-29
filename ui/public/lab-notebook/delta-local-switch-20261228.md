# Does the same model recover its reference when extra physics is disabled?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-local-switch-20261228.html) · Bay-Delta river hydraulics · 2026-12-28 · completed

A reach can return to the original Sturgeon transport exactly. That alone cannot guarantee the same error as DSM2.

## Question

What can we guarantee by switching the transport at particular faces?

## Method

Keep one shared Sturgeon water solve and mixed nodes. Add a conservative donor switch on the sending cell at each interior and outgoing end face. Check blank policy and explicit reference on one selected cell. Test cell-mean advection on four whole reaches (41, 51, 436, 438), a narrower junction-only alternative and a second alternative using the cell mean at only the two bank-side end cells per selected reach. These are the four previously losing reaches. No other site or time switch. Test synthetic reversed flows and mass closure. No external DSM2 output enters any model state.

## Measured

Require exact identity with the guarded baseline when the switch is off. For a candidate require lower Antioch median RMSE and MAE, a majority of supported improvements there, no loss of interior QUAL wins over the whole and days 1 to 5 and lower matched mean RMSE over all 21 interior pairs. Rerun every geometry surviving the screening checks across six dates. Keep forcing and observation masks fixed. Check finite nonnegative tracer and relative transport residual below 1e-6. Reject any supported conductivity RMSE loss above 5 percent on any of seven intervals, fewer wins against holding for all or excluded gauges, or higher mean or median paired percentage RMSE on whole or week two. Use 24 or more readings and compare all 43 stations. Require no discharge RMSE loss above 5 percent at the four sites or more than 15 minutes worse median reversal timing. No tuning to failed windows.

## Results

The unchanged, single-cell restoration and port-recording controls reproduced all 43 time series exactly at every start. Eight small policy checks exercised opposite flux directions and local mass.

Using the donor mean throughout the four reaches raised average relative whole-window error by 1.22%. Only changing the end cells raised it by 0.058%. A node-only change made very little difference.

## Physics

One conservative face flux governs both neighbors. Network forcing and junction concentrations can still differ between solvers.

## Prediction

The four-reach mean gave up two wins against holding the final observation. None of the three options cleared all station and time checks.

## Decision

Keep the local switch as research infrastructure and reject these replacements for routine transport.

## Limitations

Sturgeon 2.1.3 d4fb95ab plus the earlier guarded Delta restart (research_start.initialize, notebook manifest 8d4000f2). Use all six previous development starts in 2026, August 19, September 3, October 3 and 18 and November 2 at 08 UTC for 336 hours, November 19 at 12 UTC for 332. Use the same issue cutoff, physical clocks and eight stations excluded from the restart. Historical boundaries can be reconstructed after issue. No new real-time skill claims. Do not open the protected reserve. No production change.

These development windows have been examined before. Sensor locations and provisional readings carry uncertainty. Historical forcing can include reconstructed values. No change was deployed.

## Reproduction

Use reproduce.md and receipts.json for run order and input hashes. See matched.md for station support. Full hydraulic and transport reruns need the original private packages.

## Record history

- 2026-12-28 · Registered before evaluating the new candidate.
- 2026-12-29 · Closed the record after the research guest checks. Keep the local switch as research infrastructure and reject these replacements for routine transport.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-local-switch-20261228.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-local-switch-20261228.json)
