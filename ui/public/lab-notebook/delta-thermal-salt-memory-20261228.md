# Can thermal memory translate into a connected salt restart?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-thermal-salt-memory-20261228.html) · Bay-Delta river hydraulics · 2026-12-28 · completed

Updating only the observed channels reduced overall salt errors more than spreading the corrections.

## Question

The successful heat test shrinks uncertain anomalies. Can independent anchors constrain which water needs a correction without replacing the hydraulic solution?

## Method

Represent each reach as one control volume for a pre-issue correction field. Connect neighbors by measured model exchange through shared nodes using prior mean absolute fluxes, with a storage penalty equal to channel volume divided by 25 hours. Apply the gate on eligible measurements first. Compare a screened harmonic extension of the residual to a directed extension following upstream supply and to strictly local corrections. Use transport-weighted supply conservation at each junction, excluding reservoirs, pumps and unmodeled routes. Restrict excursions to the existing ratio limits. Preserve the corrected initial inventory ledger.

## Measured

Require the original full and excluded safety rules, both mean paired improvements, no reduction in QUAL wins and lower matched mean error, and more full-window wins than holding under the existing benchmark. Continue to reject a 5% loss at a single supported location. Rerun every geometry surviving the screening checks across six dates. Keep forcing and observation masks fixed. Check finite nonnegative tracer and relative transport residual below 1e-6. Reject any supported conductivity RMSE loss above 5 percent on any of seven intervals, fewer wins against holding for all or excluded gauges, or higher mean or median paired percentage RMSE on whole or week two. Use 24 or more readings and compare all 43 stations. Require no discharge RMSE loss above 5 percent at the four sites or more than 15 minutes worse median reversal timing. No tuning to failed windows.

## Results

The direct update cut mean station-relative RMSE 2.67%. Wins rose from 14 to 17 against QUAL and from 96 to 102 against holding. Mean matched RMSE fell by 10.53 µS/cm.

The two-day Sherman Island error rose 30.38%. Extending the correction along incoming water or both directions lost 30.14% and 42.66% at Liberty over the full window.

## Physics

The graph accounts for previous internal flows. One point reading can still misrepresent the channel mean.

## Prediction

A regional improvement is insufficient with large misses at individual sites. Holding still wins most station starts.

## Decision

Reject all three forms and test the observed water footprint.

## Limitations

Sturgeon 2.1.3 d4fb95ab plus the earlier guarded Delta restart (research_start.initialize, notebook manifest 8d4000f2). Use all six previous development starts in 2026, August 19, September 3, October 3 and 18 and November 2 at 08 UTC for 336 hours, November 19 at 12 UTC for 332. Use the same issue cutoff, physical clocks and eight stations excluded from the restart. Historical boundaries can be reconstructed after issue. No new real-time skill claims. Do not open the protected reserve. No production change.

These development windows have been examined before. Sensor locations and provisional readings carry uncertainty. Historical forcing can include reconstructed values. No change was deployed.

## Reproduction

Use reproduce.md and receipts.json for run order and input hashes. See matched.md for station support. Full hydraulic and transport reruns need the original private packages.

## Record history

- 2026-12-28 · Registered before evaluating the new candidate.
- 2026-12-29 · Closed the record after the research guest checks. Reject all three forms and test the observed water footprint.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-thermal-salt-memory-20261228.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-thermal-salt-memory-20261228.json)
