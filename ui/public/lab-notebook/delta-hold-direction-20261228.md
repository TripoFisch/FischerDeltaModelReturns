# Why does the last reading beat the salt model?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-hold-direction-20261228.html) · Delta salinity · 2026-12-28 · completed

Overshoot accounted for 82 of 135 losses to repeating the last reading.

## Question

When a forecast loses, did it move in the wrong direction or move too far? Which part came from a sustained offset?

## Method

For all 43 sites and six dates pair the earlier guarded simulation with the exact issue hold and observed conductivity. For each horizon and at least 24 common readings split excess mean squared error into mean squared forecast change minus twice its product with actual change, both relative to hold. Repeat on means and residuals of 25-hour blocks, weighted by support, with a 24-hour sensitivity. Classify losses by sign of the product. Show site and withheld results separately. Also audit the nominal spreadtwice candidate.

## Measured

Require exact reconstruction and reproduction of the reference 96 wins from 231. This is diagnostic only. No choice can use target readings. No promotion.

## Results

The guarded calculation won 96 of 231 comparisons. Mean station-start errors were 436.12 µS/cm for Sturgeon and 601.71 for holding, so large gains can coexist with many small losses. At excluded stations it won 23 of 48.

The other 53 losses had no positive alignment between predicted and actual changes from the hold. The 25-hour mean explained the larger share of excess error in 115 losses. With 24 hours it was 117. The spreadtwice trial turned one overshoot into a win.

## Physics

The decomposition isolates the projected response and the contribution of the background level. It cannot attribute a cause to a particular channel.

## Prediction

A retrospectively optimal gain would use the answer. Only fully elapsed earlier starts are useful for a prediction test.

## Decision

Keep the diagnostic. Test point forecasts separately from the salt solver.

## Limitations

Sturgeon 2.1.3 d4fb95ab plus the earlier guarded Delta restart (research_start.initialize, notebook manifest 8d4000f2). Use all six previous development starts in 2026, August 19, September 3, October 3 and 18 and November 2 at 08 UTC for 336 hours, November 19 at 12 UTC for 332. Use the same issue cutoff, physical clocks and eight stations excluded from the restart. Historical boundaries can be reconstructed after issue. No new real-time skill claims. Do not open the protected reserve. No production change.

These development windows have been examined before. Sensor locations and provisional readings carry uncertainty. Historical forcing can include reconstructed values. No change was deployed.

## Reproduction

Use reproduce.md and receipts.json for run order and input hashes. See matched.md for station support. Full hydraulic and transport reruns need the original private packages.

## Record history

- 2026-12-28 · Registered before evaluating the new candidate.
- 2026-12-29 · Closed the record after the research guest checks. Keep the diagnostic. Test point forecasts separately from the salt solver.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-hold-direction-20261228.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-hold-direction-20261228.json)
