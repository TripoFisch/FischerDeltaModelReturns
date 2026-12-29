# Can uncertainty shrink a tidal excursion without discarding its shape?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-salt-uncertain-footprint-20261228.html) · Bay-Delta river hydraulics · 2026-12-28 · completed

Requiring the same discrepancy in both halves of a tide improved the risk profile.

## Question

The triangular extent improved means and most gauges but still made a two-day miss 7.64% worse. Short-lived discrepancies may be less reliable than persistent ones.

## Method

Keep the triangular spatial rule as specified. Compare weighting it by the ratio of squared signal to squared signal plus prior residual variance, by the same confidence on repeated half tides only, or by the persistent signal shared by all four quarter tides. Compute support on issue inputs only. No specific site exceptions.

## Measured

Apply delta-ec-halfday. Among survivors choose lowest mean whole paired percentage, then week two. Require both all and withheld improvement, strictly more than 96 wins against holding, no matched QUAL loss on mean or win counts over full and five days, all temporal checks and independent perturbations before promotion. Rerun every geometry surviving the screening checks across six dates. Keep forcing and observation masks fixed. Check finite nonnegative tracer and relative transport residual below 1e-6. Reject any supported conductivity RMSE loss above 5 percent on any of seven intervals, fewer wins against holding for all or excluded gauges, or higher mean or median paired percentage RMSE on whole or week two. Use 24 or more readings and compare all 43 stations. Require no discharge RMSE loss above 5 percent at the four sites or more than 15 minutes worse median reversal timing. No tuning to failed windows.

## Results

The full-tide variance rule cut mean relative error by 0.558% but increased one two-day miss by 5.21%. The four-quarter alternative increased one miss by 6.16%.

The repeated and variance-weighted rule cut mean relative RMSE 0.478%, the median 0.113%, excluded sites 0.29% and week two 0.204%. It won 97 of 231 comparisons with holding and 15 of 21 with QUAL. The largest adverse change was 4.975%.

## Physics

A single extreme particle path still defines the edge of the corrected water.

## Prediction

The joint nominal selection favored spreadtwice. Later perturbations disqualified it.

## Decision

Retain the frozen selection record and reject its adoption after the sensitivity experiment.

## Limitations

Sturgeon 2.1.3 d4fb95ab plus the earlier guarded Delta restart (research_start.initialize, notebook manifest 8d4000f2). Use all six previous development starts in 2026, August 19, September 3, October 3 and 18 and November 2 at 08 UTC for 336 hours, November 19 at 12 UTC for 332. Use the same issue cutoff, physical clocks and eight stations excluded from the restart. Historical boundaries can be reconstructed after issue. No new real-time skill claims. Do not open the protected reserve. No production change.

These development windows have been examined before. Sensor locations and provisional readings carry uncertainty. Historical forcing can include reconstructed values. No change was deployed.

## Reproduction

Use reproduce.md and receipts.json for run order and input hashes. See matched.md for station support. Full hydraulic and transport reruns need the original private packages.

## Record history

- 2026-12-28 · Registered before evaluating the new candidate.
- 2026-12-29 · Closed the record after the research guest checks. Retain the frozen selection record and reject its adoption after the sensitivity experiment.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-salt-uncertain-footprint-20261228.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-salt-uncertain-footprint-20261228.json)
