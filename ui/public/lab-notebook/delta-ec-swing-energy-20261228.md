# Can a strong but ordinary tidal excursion explain the apparent offset?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-ec-swing-energy-20261228.html) · Delta salinity · 2026-12-28 · completed

Suppressing offsets that could be ordinary tide energy gave up the excluded-site benefit in week two.

## Question

A large mismatch is less persuasive if moving the sampler to another part of the tidal excursion could explain it.

## Method

For the offset beyond the unchanged sensor allowance, estimate recoverable signal power by subtracting the largest of three variances, the prior modeled tide, the measured tide, and the mismatch. Separately test a conservative sum of measured and modeled variances as a random-phase uncertainty. Use the nonnegative fraction of power remaining and the mean surviving parcel triangle. Keep all sites and outputs unchanged in the comparison.

## Measured

Use delta-ec-hourly-consensus jointly. A failure stops that alternative.

## Results

Using the largest variance reduced the whole-period mean 0.212%. Using both marginal variances reduced it 0.211%. Both kept the full 14 of 21 nominal wins.

On excluded gauges week-two mean relative RMSE rose 0.00189% and 0.00357%, respectively. The sum also raised the nominal full matched mean slightly.

## Physics

The calculation discounts differences that can be explained by ordinary concentration swings. It cannot distinguish a moving front from a vertical sampling difference.

## Prediction

Very small regressions still failed the advance rule.

## Decision

Reject both estimates without additional perturbations.

## Limitations

Sturgeon 2.1.3 d4fb95ab plus the earlier guarded Delta restart (research_start.initialize, notebook manifest 8d4000f2). Use all six previous development starts in 2026, August 19, September 3, October 3 and 18 and November 2 at 08 UTC for 336 hours, November 19 at 12 UTC for 332. Use the same issue cutoff, physical clocks and eight stations excluded from the restart. Historical boundaries can be reconstructed after issue. No new real-time skill claims. Do not open the protected reserve. No production change.

These development windows have been examined before. Sensor locations and provisional readings carry uncertainty. Historical forcing can include reconstructed values. No change was deployed.

## Reproduction

Use reproduce.md and receipts.json for run order and input hashes. See matched.md for station support. Full hydraulic and transport reruns need the original private packages.

## Record history

- 2026-12-28 · Registered before evaluating the new candidate.
- 2026-12-29 · Closed the record after the research guest checks. Reject both estimates without additional perturbations.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-ec-swing-energy-20261228.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-ec-swing-energy-20261228.json)
