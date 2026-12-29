# How much of a channel can one conductivity reading represent?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-ec-turnover-20261228.html) · Bay-Delta river hydraulics · 2026-12-28 · completed

Retaining the correction only in slow water limited the worst loss but added no wins.

## Question

Can the volume that passed a gauge limit the water affected by a restart?

## Method

Keep both the full and half-tide local approaches. Limit the local adjustment to the fraction of channel volume swept in a 25-hour period based on the absolute prior measured-model discharge at the station, saturating as a mixed replacement. Try the opposite residence hypothesis weighting by the fraction of the original water still held, and a shrinking weight based on the last 25 hours of pre-issue disagreement variability. Use only original supplied gauge channels.

## Measured

Use delta-ec-halfday rules. Trials screen local alternatives with the same issue ledger. Shrinkage uses residual signal power relative to total residual plus unresolved temporal variance. No membership or coefficient chosen for a particular instrument or date. Rerun every geometry surviving the screening checks across six dates. Keep forcing and observation masks fixed. Check finite nonnegative tracer and relative transport residual below 1e-6. Reject any supported conductivity RMSE loss above 5 percent on any of seven intervals, fewer wins against holding for all or excluded gauges, or higher mean or median paired percentage RMSE on whole or week two. Use 24 or more readings and compare all 43 stations. Require no discharge RMSE loss above 5 percent at the four sites or more than 15 minutes worse median reversal timing. No tuning to failed windows.

## Results

The estimated resident fraction cut mean relative error 0.114%, and the two-tide version 0.103%. No tested loss exceeded 0.8% for either, but both stayed at 96 hold wins.

Using the exchanged fraction or the variance weighting alone gave six extra hold wins. Their largest losses remained above 18%.

## Physics

A mixed-volume approximation cannot distinguish tidally returning water from water that has left permanently.

## Prediction

The safer pair failed the additional-win condition. The stronger pair missed the site limits.

## Decision

Keep the turnover diagnostic. Reject the four other variants and leave the reference unchanged.

## Limitations

Sturgeon 2.1.3 d4fb95ab plus the earlier guarded Delta restart (research_start.initialize, notebook manifest 8d4000f2). Use all six previous development starts in 2026, August 19, September 3, October 3 and 18 and November 2 at 08 UTC for 336 hours, November 19 at 12 UTC for 332. Use the same issue cutoff, physical clocks and eight stations excluded from the restart. Historical boundaries can be reconstructed after issue. No new real-time skill claims. Do not open the protected reserve. No production change.

These development windows have been examined before. Sensor locations and provisional readings carry uncertainty. Historical forcing can include reconstructed values. No change was deployed.

## Reproduction

Use reproduce.md and receipts.json for run order and input hashes. See matched.md for station support. Full hydraulic and transport reruns need the original private packages.

## Record history

- 2026-12-28 · Registered before evaluating the new candidate.
- 2026-12-29 · Closed the record after the research guest checks. Keep the turnover diagnostic. Reject the four other variants and leave the reference unchanged.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-ec-turnover-20261228.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-ec-turnover-20261228.json)
