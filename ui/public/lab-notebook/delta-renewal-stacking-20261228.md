# Can we combine better water initialization with a more realistic gauge report?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-renewal-stacking-20261228.html) · Delta salinity · 2026-12-28 · completed

Combining the initial condition and local sensor estimate improved the historical score.

## Question

The estimator might correct the same input error twice.

## Method

Use the frozen quietmean result, no further calibration. Apply each of the three outside-band renewal rules on its own first 25 modeled hours with the original pre-issue signal. Compare with the earlier research control, the unmodified quietmean predictions and the corresponding point estimate on the earlier control. Keep all eight withheld estimates equal to the quietmean solver. Pair the same hold, time and QUAL records.

## Measured

Compare seven periods. Require both component experiments to pass all their own stress tests, no 5% losses against the earlier control or either component, no lost whole holding wins, unchanged QUAL performance versus quietmean and smaller mean percentage change than either component on the whole. No promotion to a live forecast.

## Results

The mixing, displacement and surviving-water combinations reduced mean relative error 0.627%, 0.405% and 0.475%. All three won 98 of 231 against holding and 16 of 21 against QUAL.

The eight excluded gauge forecasts were identical to quietmean. The gain over QUAL came entirely from that physical calculation.

## Physics

The combined estimates still depended on a physical restart that failed one omission, and complete mixing failed its own point check.

## Prediction

Passing the paired comparison cannot replace the independent robustness tests.

## Decision

Reject all three combinations using quietmean.

## Limitations

Sturgeon 2.1.3 d4fb95ab plus the earlier guarded Delta restart (research_start.initialize, notebook manifest 8d4000f2). Use all six previous development starts in 2026, August 19, September 3, October 3 and 18 and November 2 at 08 UTC for 336 hours, November 19 at 12 UTC for 332. Use the same issue cutoff, physical clocks and eight stations excluded from the restart. Historical boundaries can be reconstructed after issue. No new real-time skill claims. Do not open the protected reserve. No production change.

These development windows have been examined before. Sensor locations and provisional readings carry uncertainty. Historical forcing can include reconstructed values. No change was deployed.

## Reproduction

Use reproduce.md and receipts.json for run order and input hashes. See matched.md for station support. Full hydraulic and transport reruns need the original private packages.

## Record history

- 2026-12-28 · Registered before evaluating the new candidate.
- 2026-12-29 · Closed the record after the research guest checks. Reject all three combinations using quietmean.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-renewal-stacking-20261228.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-renewal-stacking-20261228.json)
