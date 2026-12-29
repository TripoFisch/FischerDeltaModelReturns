# Will a second tide protect the local conductivity update?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-ec-halfday-20261228.html) · Bay-Delta river hydraulics · 2026-12-28 · completed

Two or four same-sign intervals did not protect the early forecast.

## Question

The direct new anchor increased wins against QUAL but lost at specific times. Are repeated signs or significance tests portable across the Delta?

## Method

Repeat the direct, on-channel starting correction using the smaller common signal in the two 12.5-hour halves, the signal that persists through four quarter tides, or the common signal of overlapping averages shifted a quarter tide. Keep the existing full-tide dead band, count and ratio checks. Require at least half the nominal hours in each subinterval. Reject any unreliable sign.

## Measured

Use delta-thermal-salt-memory paired and physical rules. Require full and five-day QUAL gains or ties on wins and smaller matched mean error, more than the original 96 wins against holding, and the seven-band gates. Report whether holding still wins overall. Rerun every geometry surviving the screening checks across six dates. Keep forcing and observation masks fixed. Check finite nonnegative tracer and relative transport residual below 1e-6. Reject any supported conductivity RMSE loss above 5 percent on any of seven intervals, fewer wins against holding for all or excluded gauges, or higher mean or median paired percentage RMSE on whole or week two. Use 24 or more readings and compare all 43 stations. Require no discharge RMSE loss above 5 percent at the four sites or more than 15 minutes worse median reversal timing. No tuning to failed windows.

## Results

Two half tides cut mean relative RMSE 2.28%, with 17 QUAL wins and 102 wins out of 231 against holding. Four quarters reduced it 1.78%, with 16 and 102 wins.

The worst short-window losses were 29.03% and 23.28%. Overlapping half tides also lost 29.03%.

## Physics

A signal can persist at one gauge without filling the whole physical reach.

## Prediction

No variant passed the seven-window screen.

## Decision

Reject the full-reach temporal filters.

## Limitations

Sturgeon 2.1.3 d4fb95ab plus the earlier guarded Delta restart (research_start.initialize, notebook manifest 8d4000f2). Use all six previous development starts in 2026, August 19, September 3, October 3 and 18 and November 2 at 08 UTC for 336 hours, November 19 at 12 UTC for 332. Use the same issue cutoff, physical clocks and eight stations excluded from the restart. Historical boundaries can be reconstructed after issue. No new real-time skill claims. Do not open the protected reserve. No production change.

These development windows have been examined before. Sensor locations and provisional readings carry uncertainty. Historical forcing can include reconstructed values. No change was deployed.

## Reproduction

Use reproduce.md and receipts.json for run order and input hashes. See matched.md for station support. Full hydraulic and transport reruns need the original private packages.

## Record history

- 2026-12-28 · Registered before evaluating the new candidate.
- 2026-12-29 · Closed the record after the research guest checks. Reject the full-reach temporal filters.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-ec-halfday-20261228.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-ec-halfday-20261228.json)
